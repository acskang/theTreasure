from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import transaction
from django.test import override_settings
from django.test import TestCase
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient
from io import BytesIO
import shutil
import tempfile
from PIL import Image, ImageDraw

from .jigsaw_services import (
    copy_jigsaw_final_image_to_hint,
    generate_jigsaw_pieces,
)
from .jigsaw_unlock_services import start_game, unlock_piece_for_participation
from .models import (
    Game,
    GameEventLog,
    GameParticipation,
    Hint,
    HintRequest,
    JigsawHintTemplate,
    JigsawPieceUnlock,
    Treasure,
    TreasureCertificate,
    TreasureClaim,
    TreasureClaimVerification,
    TreasureImage,
)
from .services import approve_participation, approve_treasure_claim, join_game, redeem_certificate, respond_hint_request, announce_game
from .treasure_verification_services import compare_treasure_images

TEST_MEDIA_ROOT = tempfile.mkdtemp()


class TreasureSmokeTest(TestCase):
    def setUp(self):
        self.host = User.objects.create_user(username="host1", password="password")
        self.explorer = User.objects.create_user(username="explorer1", password="password")
        self.audience = User.objects.create_user(username="audience1", password="password")
        self.treasure = Treasure.objects.create(
            title="1만원 교환권",
            description="테스트 보물",
            estimated_value=10000,
            expires_days=7,
        )
        self.game = Game.objects.create(
            host=self.host,
            treasure=self.treasure,
            title="강남역 보물찾기",
            description="강남역 근처의 보물을 찾아보세요.",
            participation_type=Game.ParticipationType.APPROVAL,
            max_explorers=5,
            audience_enabled=True,
        )
        Hint.objects.create(
            game=self.game,
            created_by=self.host,
            title="첫 번째 힌트",
            content_text="빨간 간판 근처를 찾아보세요.",
            hint_type=Hint.HintType.TEXT,
            status=Hint.Status.PUBLISHED,
            is_first_hint=True,
        )
        announce_game(self.game, self.host)
        self.client = APIClient()

    def authenticate(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def test_mvp_smoke_flow(self):
        login_response = self.client.post("/api/auth/login/", {"username": "explorer1", "password": "password"}, format="json")
        self.assertEqual(login_response.status_code, 200)
        self.assertIn("token", login_response.data)

        self.authenticate(self.explorer)
        board_response = self.client.get("/api/games/")
        self.assertEqual(board_response.status_code, 200)
        self.assertEqual(len(board_response.data), 1)

        detail_response = self.client.get(f"/api/games/{self.game.id}/")
        self.assertEqual(detail_response.status_code, 200)
        self.assertEqual(detail_response.data["status"], Game.Status.ANNOUNCED)

        join_response = self.client.post(f"/api/games/{self.game.id}/join/")
        self.assertEqual(join_response.status_code, 200)
        self.assertEqual(join_response.data["status"], "REQUESTED")

        participation = self.game.participations.get(explorer=self.explorer)
        approve_participation(participation, self.host)
        participation.refresh_from_db()
        self.assertEqual(participation.status, "APPROVED")

        hints_response = self.client.get(f"/api/games/{self.game.id}/hints/")
        self.assertEqual(hints_response.status_code, 200)
        self.assertEqual(len(hints_response.data), 1)

        hint_request_response = self.client.post(
            f"/api/games/{self.game.id}/hint-requests/",
            {"request_message": "추가 힌트를 요청합니다."},
            format="json",
        )
        self.assertEqual(hint_request_response.status_code, 201)
        hint_request = HintRequest.objects.get(id=hint_request_response.data["id"])
        response_hint = Hint(
            game=self.game,
            created_by=self.host,
            title="개인 힌트",
            content_text="계단 아래를 확인하세요.",
            hint_type=Hint.HintType.TEXT,
        )
        respond_hint_request(hint_request, response_hint, self.host)

        hints_response = self.client.get(f"/api/games/{self.game.id}/hints/")
        self.assertEqual(hints_response.status_code, 200)
        self.assertEqual(len(hints_response.data), 2)

        image = SimpleUploadedFile("claim.jpg", self._tiny_gif(), content_type="image/gif")
        claim_response = self.client.post(
            f"/api/games/{self.game.id}/claims/",
            {"claim_message": "보물을 찾았습니다.", "claim_image": image},
            format="multipart",
        )
        self.assertEqual(claim_response.status_code, 201)
        claim = self.game.claims.get(id=claim_response.data["id"])
        certificate = approve_treasure_claim(claim, self.host)
        self.assertEqual(certificate.status, TreasureCertificate.Status.ISSUED)

        certificate_response = self.client.get("/api/certificates/")
        self.assertEqual(certificate_response.status_code, 200)
        self.assertEqual(len(certificate_response.data), 1)

        self.authenticate(self.audience)
        status_response = self.client.get(f"/api/games/{self.game.id}/audience/status/")
        self.assertEqual(status_response.status_code, 200)
        self.assertTrue(status_response.data["certificate_issued"])

        events_response = self.client.get(f"/api/games/{self.game.id}/audience/events/")
        self.assertEqual(events_response.status_code, 200)
        self.assertGreaterEqual(len(events_response.data), 1)

        redeemed = redeem_certificate(certificate, self.host)
        self.assertEqual(redeemed.status, TreasureCertificate.Status.REDEEMED)

    @staticmethod
    def _tiny_gif():
        return (
            b"GIF89a\x01\x00\x01\x00\x80\x00\x00"
            b"\x00\x00\x00\xff\xff\xff!\xf9\x04\x01"
            b"\x00\x00\x00\x00,\x00\x00\x00\x00\x01"
            b"\x00\x01\x00\x00\x02\x02L\x01\x00;"
        )

# Create your tests here.


class ManualUxTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="manual-user", password="password")

    def test_base_template_has_theme_toggle_on_login(self):
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-theme="default"')
        self.assertContains(response, 'data-theme-choice="default"')
        self.assertContains(response, 'data-theme-choice="dark"')
        self.assertContains(response, 'src="/static/js/theme.js"')

    def test_manual_requires_login(self):
        response = self.client.get(reverse("manual-home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])

    def test_manual_home_renders_document_browser(self):
        self.client.login(username="manual-user", password="password")
        response = self.client.get(reverse("manual-home"), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "theTreasure 매뉴얼")
        self.assertContains(response, "manual-stage-file-map")
        self.assertContains(response, "data-manual-sidebar-toggle")

    def test_manual_raw_view_serves_docs_file(self):
        self.client.login(username="manual-user", password="password")
        response = self.client.get(reverse("manual-raw-view", kwargs={"doc_path": "README.md"}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/plain; charset=utf-8")
        self.assertContains(response, "theTreasure", status_code=200)


class RelaxedSignupTest(TestCase):
    def test_signup_accepts_short_numeric_password(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "u",
                "password": "1",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="u").exists())
        self.assertTrue(self.client.login(username="u", password="1"))


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class CertificateTreasureSetupTest(TestCase):
    def setUp(self):
        self.host = User.objects.create_user(username="cert-host", password="password")

    def image_file(self, name="treasure.png", color=(220, 20, 20), size=(80, 80)):
        buffer = BytesIO()
        Image.new("RGB", size, color=color).save(buffer, format="PNG")
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")

    def test_treasure_image_crud_blocks_delete_after_certificate_link(self):
        self.client.login(username="cert-host", password="password")
        create_response = self.client.post(
            reverse("games:treasure_image_create"),
            {
                "title": "현장 보물 사진",
                "image": self.image_file("treasure-create.png"),
                "note": "숨기기 전 촬영",
            },
        )
        self.assertEqual(create_response.status_code, 302)
        treasure_image = TreasureImage.objects.get(title="현장 보물 사진")

        detail_response = self.client.get(reverse("games:treasure_image_detail", kwargs={"image_id": treasure_image.id}))
        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, "현장 보물 사진")

        update_response = self.client.post(
            reverse("games:treasure_image_update", kwargs={"image_id": treasure_image.id}),
            {
                "title": "수정된 보물 사진",
                "image": self.image_file("treasure-update.png", color=(20, 120, 200)),
                "note": "수정 메모",
            },
        )
        self.assertEqual(update_response.status_code, 302)
        treasure_image.refresh_from_db()
        self.assertEqual(treasure_image.title, "수정된 보물 사진")

        Treasure.objects.create(
            title="연결 인증서",
            created_by=self.host,
            treasure_image=treasure_image,
            description="삭제 방지 테스트",
            estimated_value=10000,
            expires_days=7,
        )
        delete_response = self.client.post(reverse("games:treasure_image_delete", kwargs={"image_id": treasure_image.id}))
        self.assertEqual(delete_response.status_code, 302)
        self.assertTrue(TreasureImage.objects.filter(id=treasure_image.id).exists())

    def test_unlinked_treasure_image_can_be_deleted(self):
        treasure_image = TreasureImage.objects.create(
            created_by=self.host,
            title="삭제할 보물 사진",
            image=self.image_file("treasure-delete.png"),
        )
        self.client.login(username="cert-host", password="password")
        response = self.client.post(reverse("games:treasure_image_delete", kwargs={"image_id": treasure_image.id}))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(TreasureImage.objects.filter(id=treasure_image.id).exists())

    def test_certificate_screen_creates_treasure_for_game_setup(self):
        treasure_image = TreasureImage.objects.create(
            created_by=self.host,
            title="1만원 상품권 사진",
            image=self.image_file("treasure-cert.png"),
        )
        self.client.login(username="cert-host", password="password")
        response = self.client.post(
            reverse("games:certificate_list"),
            {
                "treasure_image": treasure_image.id,
                "title": "1만원 상품권",
                "description": "성공 보상",
                "estimated_value": 10000,
                "expires_days": 7,
                "certificate_image": self.image_file("certificate-template.png", color=(245, 210, 80)),
            },
        )
        self.assertEqual(response.status_code, 302)
        treasure = Treasure.objects.get(title="1만원 상품권")
        self.assertEqual(treasure.created_by, self.host)
        self.assertEqual(treasure.treasure_image, treasure_image)
        self.assertTrue(treasure.certificate_image)

        response = self.client.get(reverse("games:game_create"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "1만원 상품권")

    def test_game_create_selects_quest_map_and_uses_linked_voucher(self):
        treasure_image = TreasureImage.objects.create(
            created_by=self.host,
            title="게임 연결 보물 사진",
            image=self.image_file("treasure-game.png"),
        )
        treasure = Treasure.objects.create(
            title="게임 연결 보상",
            created_by=self.host,
            treasure_image=treasure_image,
            description="게임에서 선택할 보상",
            estimated_value=10000,
            expires_days=7,
        )
        template = JigsawHintTemplate.objects.create(
            created_by=self.host,
            voucher=treasure,
            title="보상 선택 퀘스트 맵",
            original_image=self.image_file("quest-map.png"),
            grid_size=3,
        )
        generate_jigsaw_pieces(template)
        self.client.login(username="cert-host", password="password")
        response = self.client.post(
            reverse("games:game_create"),
            {
                "game-title": "보상 선택 게임",
                "game-description": "보상 선택 테스트",
                "game-participation_type": Game.ParticipationType.FIRST_COME,
                "game-max_explorers": 1,
                "game-audience_enabled": "on",
                "game-first_hint_jigsaw_template": template.id,
            },
        )
        self.assertEqual(response.status_code, 302)
        game = Game.objects.get(title="보상 선택 게임")
        self.assertEqual(game.treasure, treasure)
        self.assertTrue(game.hints.filter(is_first_hint=True, jigsaw_template=template).exists())

        response = self.client.get(reverse("games:game_detail", kwargs={"game_id": game.id}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "퀘스트 맵")
        self.assertContains(response, "보상 선택 퀘스트 맵")
        self.assertNotContains(response, "#0 · r0 c0")
        self.assertNotContains(response, "인증서 보물 이미지")


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class TreasurePhotoVerificationTest(TestCase):
    def setUp(self):
        self.host = User.objects.create_user(username="verify-host", password="password")
        self.other_host = User.objects.create_user(username="verify-other-host", password="password")
        self.explorer = User.objects.create_user(username="verify-explorer", password="password")
        self.treasure = Treasure.objects.create(
            title="자동 검증 보물",
            description="사진 검증 테스트 보물",
            expires_days=7,
        )
        self.game = Game.objects.create(
            host=self.host,
            treasure=self.treasure,
            title="자동 검증 게임",
            description="자동 검증 테스트",
            status=Game.Status.IN_PROGRESS,
            participation_type=Game.ParticipationType.APPROVAL,
            max_explorers=2,
            audience_enabled=True,
        )
        self.participation = GameParticipation.objects.create(
            game=self.game,
            explorer=self.explorer,
            status=GameParticipation.Status.APPROVED,
        )

    def image_file(self, name="treasure.png", color=(220, 20, 20), size=(80, 80)):
        buffer = BytesIO()
        Image.new("RGB", size, color=color).save(buffer, format="PNG")
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")

    def paper_note_image(self, name="note.png", rotated=False, with_background=False):
        paper = Image.new("RGB", (220, 120), color=(245, 245, 240))
        draw = ImageDraw.Draw(paper)
        draw.line((24, 35, 180, 35), fill=(25, 25, 25), width=8)
        draw.line((30, 70, 120, 95), fill=(25, 25, 25), width=7)
        draw.arc((150, 58, 205, 105), start=15, end=330, fill=(25, 25, 25), width=6)
        image = paper.rotate(90, expand=True) if rotated else paper
        if with_background:
            background = Image.new("RGB", (360, 320), color=(118, 72, 38))
            background.paste(image, ((background.size[0] - image.size[0]) // 2, (background.size[1] - image.size[1]) // 2))
            image = background
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")

    def authenticate(self):
        api_client = APIClient()
        token, _ = Token.objects.get_or_create(user=self.explorer)
        api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        return api_client

    def attach_treasure_image(self, image_file):
        treasure_image = TreasureImage.objects.create(
            created_by=self.host,
            title="자동 검증 기준 보물 이미지",
            image=image_file,
        )
        self.treasure.treasure_image = treasure_image
        self.treasure.save(update_fields=["treasure_image", "updated_at"])
        return treasure_image

    def test_compare_identical_images_returns_match(self):
        treasure_image = self.attach_treasure_image(self.image_file("reference.png"))
        claim_image = self.image_file("claim.png")
        claim = TreasureClaim.objects.create(
            game=self.game,
            participation=self.participation,
            claim_message="찾았습니다.",
            claim_image=claim_image,
        )
        result = compare_treasure_images(treasure_image.image.path, claim.claim_image.path)
        self.assertEqual(result["decision"], TreasureClaimVerification.Decision.MATCH)

    def test_compare_rotated_paper_with_background_returns_match(self):
        treasure_image = self.attach_treasure_image(self.paper_note_image("reference-note.png"))
        claim = TreasureClaim.objects.create(
            game=self.game,
            participation=self.participation,
            claim_message="찾았습니다.",
            claim_image=self.paper_note_image("claim-note.png", rotated=True, with_background=True),
        )
        result = compare_treasure_images(treasure_image.image.path, claim.claim_image.path)
        self.assertEqual(result["decision"], TreasureClaimVerification.Decision.MATCH)
        self.assertGreaterEqual(result["similarity_score"], 0.94)
        self.assertTrue(result["detail"]["document_object_match_boost"])

    def test_claim_without_reference_returns_uncertain_and_no_reference_url(self):
        api_client = self.authenticate()
        response = api_client.post(
            f"/api/games/{self.game.id}/claims/",
            {"claim_message": "보물을 찾았습니다.", "claim_image": self.image_file("claim-no-ref.png")},
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["verification"]["decision"], TreasureClaimVerification.Decision.UNCERTAIN)
        self.assertEqual(response.data["verification"]["message"], "Host가 확인 중입니다.")
        self.assertNotIn("reference_photo", response.data["verification"])
        claim = TreasureClaim.objects.get(id=response.data["id"])
        self.assertEqual(claim.status, TreasureClaim.Status.SUBMITTED)

    def test_identical_claim_image_auto_approves_issues_certificate_and_completes_game(self):
        self.attach_treasure_image(self.image_file("reference-match.png"))
        api_client = self.authenticate()
        response = api_client.post(
            f"/api/games/{self.game.id}/claims/",
            {"claim_message": "보물을 찾았습니다.", "claim_image": self.image_file("claim-match.png")},
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], TreasureClaim.Status.APPROVED)
        self.assertEqual(response.data["verification"]["decision"], TreasureClaimVerification.Decision.MATCH)
        self.assertEqual(response.data["verification"]["message"], "보물찾기 성공입니다.")
        self.assertNotIn("reference_photo", response.data["verification"])
        self.assertNotIn("treasure_image", response.data["verification"])
        self.assertIsNotNone(response.data["certificate"])

        claim = TreasureClaim.objects.get(id=response.data["id"])
        self.game.refresh_from_db()
        self.assertEqual(claim.status, TreasureClaim.Status.APPROVED)
        self.assertEqual(self.game.status, Game.Status.COMPLETED)
        self.assertTrue(TreasureCertificate.objects.filter(claim=claim, owner=self.explorer).exists())
        self.assertTrue(
            GameEventLog.objects.filter(
                game=self.game,
                event_type=GameEventLog.EventType.TREASURE_CLAIM_AUTO_APPROVED,
            ).exists()
        )

    def test_different_claim_image_keeps_manual_review_flow(self):
        self.attach_treasure_image(self.image_file("reference-red.png", color=(220, 20, 20)))
        api_client = self.authenticate()
        response = api_client.post(
            f"/api/games/{self.game.id}/claims/",
            {"claim_message": "보물을 찾았습니다.", "claim_image": self.image_file("claim-blue.png", color=(20, 80, 220))},
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn(
            response.data["verification"]["decision"],
            [TreasureClaimVerification.Decision.NOT_MATCH, TreasureClaimVerification.Decision.UNCERTAIN],
        )
        claim = TreasureClaim.objects.get(id=response.data["id"])
        self.assertEqual(claim.status, TreasureClaim.Status.SUBMITTED)
        self.assertFalse(TreasureCertificate.objects.filter(game=self.game).exists())

        certificate = approve_treasure_claim(claim, self.host)
        self.assertEqual(certificate.status, TreasureCertificate.Status.ISSUED)


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class JigsawHintTest(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.host = User.objects.create_user(username="jigsaw-host", password="password")
        self.other = User.objects.create_user(username="other-host", password="password")
        self.explorer = User.objects.create_user(username="jigsaw-explorer", password="password")
        self.treasure = Treasure.objects.create(
            title="테스트 보물",
            description="테스트 보물 설명",
            expires_days=7,
        )
        self.game = Game.objects.create(
            host=self.host,
            treasure=self.treasure,
            title="직소 테스트 게임",
            description="직소 테스트",
            participation_type=Game.ParticipationType.APPROVAL,
            max_explorers=3,
            audience_enabled=True,
        )

    def image_file(self, name="jigsaw.png", size=(120, 90), color=(20, 120, 200)):
        buffer = BytesIO()
        Image.new("RGB", size, color=color).save(buffer, format="PNG")
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")

    def create_voucher(self, title="테스트 Voucher"):
        return Treasure.objects.create(
            title=title,
            created_by=self.host,
            description="퀘스트 맵 연결 Voucher",
            estimated_value=10000,
            expires_days=7,
        )

    def create_template(self, grid_size=3):
        return JigsawHintTemplate.objects.create(
            created_by=self.host,
            voucher=self.create_voucher(title=f"Voucher {grid_size}"),
            title=f"{grid_size}x{grid_size} 템플릿",
            original_image=self.image_file(name=f"jigsaw-{grid_size}.png"),
            grid_size=grid_size,
        )

    def test_jigsaw_template_model_create(self):
        template = self.create_template()
        self.assertEqual(template.status, JigsawHintTemplate.Status.DRAFT)
        self.assertEqual(template.created_by, self.host)
        self.assertIsNotNone(template.voucher)

    def test_jigsaw_piece_model_create(self):
        template = self.create_template()
        generate_jigsaw_pieces(template)
        piece = template.pieces.get(piece_index=0)
        self.assertEqual(piece.row, 0)
        self.assertEqual(piece.col, 0)
        self.assertTrue(piece.image.name.startswith("jigsaw/pieces/"))

    def test_generate_piece_counts_for_allowed_grid_sizes(self):
        for grid_size, expected_count in [(3, 9), (4, 16), (5, 25), (6, 36)]:
            with self.subTest(grid_size=grid_size):
                template = self.create_template(grid_size=grid_size)
                generate_jigsaw_pieces(template)
                template.refresh_from_db()
                self.assertEqual(template.status, JigsawHintTemplate.Status.CONFIRMED)
                self.assertTrue(template.cropped_image)
                self.assertEqual(template.pieces.count(), expected_count)

    def test_other_user_cannot_access_jigsaw_template_web(self):
        template = self.create_template(grid_size=3)
        self.client.login(username="other-host", password="password")
        response = self.client.get(f"/host/jigsaw-hints/{template.id}/")
        self.assertEqual(response.status_code, 404)

    def test_jigsaw_host_web_create_auto_generates_confirmed_template(self):
        self.client.login(username="jigsaw-host", password="password")
        voucher = self.create_voucher("웹 플로우 Voucher")
        response = self.client.get("/host/jigsaw-hints/")
        self.assertEqual(response.status_code, 200)
        response = self.client.get("/host/jigsaw-hints/create/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, voucher.title)

        response = self.client.post(
            "/host/jigsaw-hints/create/",
            {
                "voucher": voucher.id,
                "title": "웹 플로우 템플릿",
                "grid_size": 3,
                "original_image": self.image_file(name="web-flow.png"),
            },
            follow=False,
        )
        self.assertEqual(response.status_code, 302)
        template = JigsawHintTemplate.objects.get(title="웹 플로우 템플릿")
        template.refresh_from_db()
        self.assertEqual(template.status, JigsawHintTemplate.Status.CONFIRMED)
        self.assertEqual(template.pieces.count(), 9)
        self.assertEqual(template.voucher, voucher)

    def test_jigsaw_host_web_hides_already_linked_voucher(self):
        template = self.create_confirmed_template()
        available_voucher = self.create_voucher("선택 가능한 Voucher")
        self.client.login(username="jigsaw-host", password="password")
        response = self.client.get("/host/jigsaw-hints/create/")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, template.voucher.title)
        self.assertContains(response, available_voucher.title)

    def test_map_linked_voucher_is_displayed_as_issued(self):
        template = self.create_confirmed_template()
        self.client.login(username="jigsaw-host", password="password")
        response = self.client.get(reverse("games:certificate_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, template.voucher.title)
        self.assertContains(response, template.title)
        self.assertContains(response, "ISSUED")

    def test_jigsaw_host_web_delete_unused_template(self):
        self.client.login(username="jigsaw-host", password="password")
        voucher = self.create_voucher("삭제할 Voucher")
        response = self.client.post(
            "/host/jigsaw-hints/create/",
            {
                "voucher": voucher.id,
                "title": "삭제할 템플릿",
                "grid_size": 3,
                "original_image": self.image_file(name="delete-flow.png"),
            },
        )
        self.assertEqual(response.status_code, 302)
        template = JigsawHintTemplate.objects.get(title="삭제할 템플릿")
        response = self.client.post(f"/host/jigsaw-hints/{template.id}/delete/")
        self.assertEqual(response.status_code, 302)
        self.assertFalse(JigsawHintTemplate.objects.filter(id=template.id).exists())

    def test_jigsaw_host_web_cannot_delete_used_template(self):
        template = self.create_confirmed_template()
        self.attach_jigsaw_first_hint(template)
        self.client.login(username="jigsaw-host", password="password")
        response = self.client.post(f"/host/jigsaw-hints/{template.id}/delete/")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(JigsawHintTemplate.objects.filter(id=template.id).exists())

    def test_copy_jigsaw_template_to_hint_image_and_api_url(self):
        template = self.create_template(grid_size=3)
        generate_jigsaw_pieces(template)
        hint = Hint(
            game=self.game,
            created_by=self.host,
            title="직소 첫 힌트",
            is_first_hint=True,
            status=Hint.Status.PUBLISHED,
        )
        copy_jigsaw_final_image_to_hint(template, hint)
        hint.save()
        self.assertFalse(hint.image)
        self.assertEqual(hint.jigsaw_template, template)
        self.assertEqual(hint.hint_type, Hint.HintType.TEXT)

        GameParticipation.objects.create(
            game=self.game,
            explorer=self.explorer,
            status=GameParticipation.Status.APPROVED,
        )
        api_client = APIClient()
        token, _ = Token.objects.get_or_create(user=self.explorer)
        api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = api_client.get(f"/api/games/{self.game.id}/hints/")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data[0]["image_url"])

    def test_first_hint_form_rejects_direct_image_and_jigsaw_template_together(self):
        template = self.create_template(grid_size=3)
        generate_jigsaw_pieces(template)
        self.client.login(username="jigsaw-host", password="password")
        response = self.client.post(
            f"/host/games/{self.game.id}/hints/create-first/",
            {
                "title": "중복 이미지 선택",
                "content_text": "",
                "hint_type": Hint.HintType.IMAGE,
                "jigsaw_template": template.id,
                "image": self.image_file(name="direct.png"),
            },
        )
        self.assertEqual(response.status_code, 200)


    def create_confirmed_template(self, grid_size=3):
        template = self.create_template(grid_size=grid_size)
        generate_jigsaw_pieces(template)
        return template

    def attach_jigsaw_first_hint(self, template, status=Hint.Status.DRAFT):
        hint = Hint(
            game=self.game,
            created_by=self.host,
            title="직소 첫 힌트",
            is_first_hint=True,
            status=status,
        )
        copy_jigsaw_final_image_to_hint(template, hint)
        hint.save()
        return hint

    def approve_explorer(self):
        return GameParticipation.objects.create(
            game=self.game,
            explorer=self.explorer,
            status=GameParticipation.Status.APPROVED,
        )

    def announce_with_jigsaw_participation(self):
        template = self.create_confirmed_template()
        first_hint = self.attach_jigsaw_first_hint(template)
        participation = self.approve_explorer()
        announce_game(self.game, self.host)
        return template, first_hint, participation

    def test_jigsaw_piece_unlock_model_create_and_unique(self):
        template, first_hint, participation = self.announce_with_jigsaw_participation()
        piece = template.pieces.first()
        unlock = JigsawPieceUnlock.objects.create(
            game=self.game,
            participation=participation,
            template=template,
            piece=piece,
            unlocked_by=self.host,
            unlock_reason=JigsawPieceUnlock.UnlockReason.EXTRA_HINT,
            source_hint=first_hint,
        )
        self.assertEqual(unlock.piece, piece)
        with self.assertRaises(Exception):
            with transaction.atomic():
                JigsawPieceUnlock.objects.create(
                    game=self.game,
                    participation=participation,
                    template=template,
                    piece=piece,
                    unlock_reason=JigsawPieceUnlock.UnlockReason.EXTRA_HINT,
                )

    def test_start_game_publishes_first_hint_without_unlocking_piece(self):
        template, first_hint, participation = self.announce_with_jigsaw_participation()
        start_game(self.game, self.host)
        self.game.refresh_from_db()
        first_hint.refresh_from_db()
        self.assertEqual(self.game.status, Game.Status.IN_PROGRESS)
        self.assertIsNotNone(self.game.started_at)
        self.assertEqual(first_hint.status, Hint.Status.PUBLISHED)
        self.assertEqual(
            JigsawPieceUnlock.objects.filter(
                game=self.game,
                participation=participation,
            ).count(),
            0,
        )

    def test_start_game_after_join_and_approval_are_blocked(self):
        self.announce_with_jigsaw_participation()
        start_game(self.game, self.host)
        late_user = User.objects.create_user(username="late-explorer", password="password")
        with self.assertRaises(Exception):
            join_game(self.game, late_user)
        requested = GameParticipation.objects.create(
            game=self.game,
            explorer=late_user,
            status=GameParticipation.Status.REQUESTED,
        )
        with self.assertRaises(Exception):
            approve_participation(requested, self.host)

    def test_participation_approval_unlocks_current_open_map_pieces(self):
        template = self.create_confirmed_template()
        self.attach_jigsaw_first_hint(template)
        announce_game(self.game, self.host)
        requested = GameParticipation.objects.create(
            game=self.game,
            explorer=self.explorer,
            status=GameParticipation.Status.REQUESTED,
        )
        opened_piece = template.pieces.order_by("piece_index").first()
        closed_piece = template.pieces.order_by("piece_index").last()

        self.client.login(username="jigsaw-host", password="password")
        response = self.client.post(
            reverse("games:participation_approve", kwargs={"participation_id": requested.id}),
            {"open_piece_ids": str(opened_piece.id)},
            follow=True,
        )

        requested.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(requested.status, GameParticipation.Status.APPROVED)
        self.assertTrue(
            JigsawPieceUnlock.objects.filter(
                game=self.game,
                participation=requested,
                piece=opened_piece,
                unlock_reason=JigsawPieceUnlock.UnlockReason.MANUAL,
            ).exists()
        )
        self.assertFalse(JigsawPieceUnlock.objects.filter(participation=requested, piece=closed_piece).exists())
        self.assertContains(response, self.explorer.username)

    def test_extra_hint_response_unlocks_piece_for_requester_only(self):
        template, first_hint, participation = self.announce_with_jigsaw_participation()
        start_game(self.game, self.host)
        other_user = User.objects.create_user(username="other-explorer", password="password")
        other_participation = GameParticipation.objects.create(
            game=self.game,
            explorer=other_user,
            status=GameParticipation.Status.APPROVED,
        )
        hint_request = HintRequest.objects.create(
            game=self.game,
            participation=participation,
            request_message="추가 힌트 요청",
        )
        response_hint = Hint(
            game=self.game,
            created_by=self.host,
            title="개인 힌트",
            content_text="오른쪽을 보세요.",
            hint_type=Hint.HintType.TEXT,
        )
        respond_hint_request(hint_request, response_hint, self.host)
        extra_piece = template.pieces.first()
        unlock_piece_for_participation(
            self.game,
            participation,
            extra_piece,
            self.host,
            JigsawPieceUnlock.UnlockReason.EXTRA_HINT,
            source_hint=response_hint,
            source_hint_request=hint_request,
        )
        self.assertTrue(JigsawPieceUnlock.objects.filter(participation=participation, piece=extra_piece).exists())
        self.assertFalse(JigsawPieceUnlock.objects.filter(participation=other_participation, piece=extra_piece).exists())

    def test_pending_hint_request_button_unlocks_current_open_map_piece(self):
        template, first_hint, participation = self.announce_with_jigsaw_participation()
        start_game(self.game, self.host)
        hint_request = HintRequest.objects.create(
            game=self.game,
            participation=participation,
            request_message="맵 조각 추가 요청",
        )
        open_piece = template.pieces.order_by("piece_index").first()
        closed_piece = template.pieces.order_by("piece_index").last()

        self.client.login(username="jigsaw-host", password="password")
        response = self.client.get(reverse("games:game_detail", kwargs={"game_id": self.game.id}))
        self.assertContains(response, "quest-map-participant-button--pending")

        response = self.client.post(
            reverse("games:participation_unlock_map_pieces", kwargs={"participation_id": participation.id}),
            {"open_piece_ids": str(open_piece.id)},
            follow=True,
        )

        hint_request.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(hint_request.status, HintRequest.Status.RESPONDED)
        self.assertTrue(
            JigsawPieceUnlock.objects.filter(
                participation=participation,
                piece=open_piece,
                unlock_reason=JigsawPieceUnlock.UnlockReason.EXTRA_HINT,
                source_hint_request=hint_request,
            ).exists()
        )
        self.assertFalse(JigsawPieceUnlock.objects.filter(participation=participation, piece=closed_piece).exists())

    def test_jigsaw_board_api_returns_unlocked_images_and_locked_nulls(self):
        template, first_hint, participation = self.announce_with_jigsaw_participation()
        start_game(self.game, self.host)
        unlocked_piece = template.pieces.first()
        unlock_piece_for_participation(
            self.game,
            participation,
            unlocked_piece,
            self.host,
            JigsawPieceUnlock.UnlockReason.EXTRA_HINT,
            source_hint=first_hint,
        )
        api_client = APIClient()
        token, _ = Token.objects.get_or_create(user=self.explorer)
        api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = api_client.get(f"/api/games/{self.game.id}/jigsaw-board/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["template_id"], template.id)
        self.assertEqual(response.data["unlocked_count"], 1)
        unlocked = [piece for piece in response.data["pieces"] if piece["is_unlocked"]]
        locked = [piece for piece in response.data["pieces"] if not piece["is_unlocked"]]
        self.assertTrue(unlocked[0]["image_url"])
        self.assertIsNone(locked[0]["image_url"])

    def test_jigsaw_board_api_without_template_returns_empty_board(self):
        participation = self.approve_explorer()
        Hint.objects.create(
            game=self.game,
            created_by=self.host,
            title="일반 첫 힌트",
            content_text="텍스트",
            hint_type=Hint.HintType.TEXT,
            is_first_hint=True,
            status=Hint.Status.PUBLISHED,
        )
        api_client = APIClient()
        token, _ = Token.objects.get_or_create(user=self.explorer)
        api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = api_client.get(f"/api/games/{self.game.id}/jigsaw-board/")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data["template_id"])
        self.assertEqual(response.data["pieces"], [])

    def test_first_hint_create_is_blocked_when_first_hint_already_exists(self):
        Hint.objects.create(
            game=self.game,
            created_by=self.host,
            title="기존 첫 힌트",
            content_text="이미 있음",
            hint_type=Hint.HintType.TEXT,
            is_first_hint=True,
            status=Hint.Status.DRAFT,
        )
        self.client.login(username="jigsaw-host", password="password")
        response = self.client.post(
            f"/host/games/{self.game.id}/hints/create-first/",
            {
                "title": "중복 첫 힌트",
                "content_text": "중복",
                "hint_type": Hint.HintType.TEXT,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Hint.objects.filter(game=self.game, is_first_hint=True).count(), 1)

    def test_first_hint_create_is_blocked_after_game_started(self):
        template, first_hint, participation = self.announce_with_jigsaw_participation()
        start_game(self.game, self.host)
        first_hint.is_first_hint = False
        first_hint.save(update_fields=["is_first_hint", "updated_at"])
        self.client.login(username="jigsaw-host", password="password")
        response = self.client.get(f"/host/games/{self.game.id}/hints/create-first/")
        self.assertEqual(response.status_code, 302)

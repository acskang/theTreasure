from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    GameForm,
    HintForm,
    HintResponseForm,
    JigsawHintTemplateForm,
    SignUpForm,
    TreasureForm,
    TreasureImageForm,
)
from .models import (
    Game,
    GameEventLog,
    GameParticipation,
    Hint,
    HintRequest,
    JigsawHintPiece,
    JigsawHintTemplate,
    JigsawPieceUnlock,
    Treasure,
    TreasureCertificate,
    TreasureClaim,
    TreasureImage,
)
from . import jigsaw_services, jigsaw_unlock_services, services, treasure_verification_services


def home(request):
    if request.user.is_authenticated:
        return redirect("games:dashboard")
    return redirect("login")


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "회원가입이 완료되었습니다.")
            return redirect("games:dashboard")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


def _host_game_or_404(user, game_id):
    return get_object_or_404(Game.objects.select_related("treasure__treasure_image", "host"), id=game_id, host=user)


def _ensure_host_owns_game(user, game):
    if game.host_id != user.id:
        raise PermissionDenied


def _handle_validation_error(request, error):
    messages.error(request, "; ".join(error.messages) if hasattr(error, "messages") else str(error))


@login_required
def dashboard(request):
    games = Game.objects.filter(host=request.user)
    pending_participations = GameParticipation.objects.filter(game__host=request.user, status=GameParticipation.Status.REQUESTED)
    pending_hint_requests = HintRequest.objects.filter(game__host=request.user, status=HintRequest.Status.REQUESTED)
    submitted_claims = TreasureClaim.objects.filter(game__host=request.user, status=TreasureClaim.Status.SUBMITTED)
    issued_certificates = TreasureCertificate.objects.filter(game__host=request.user, status=TreasureCertificate.Status.ISSUED)
    issued_vouchers = Treasure.objects.filter(created_by=request.user, quest_map__isnull=False)
    context = {
        "game_count": games.count(),
        "announced_count": games.filter(status=Game.Status.ANNOUNCED).count(),
        "in_progress_count": games.filter(status=Game.Status.IN_PROGRESS).count(),
        "pending_participation_count": pending_participations.count(),
        "pending_hint_request_count": pending_hint_requests.count(),
        "submitted_claim_count": submitted_claims.count(),
        "certificate_count": issued_vouchers.count(),
        "jigsaw_template_count": JigsawHintTemplate.objects.filter(created_by=request.user).count(),
        "recent_games": games.select_related("treasure").order_by("-created_at")[:5],
        "pending_participations": pending_participations.select_related("game", "explorer").order_by("-requested_at")[:5],
        "pending_hint_requests": pending_hint_requests.select_related("game", "participation__explorer").order_by("-requested_at")[:5],
        "submitted_claims": submitted_claims.select_related("game", "participation__explorer").order_by("-created_at")[:5],
        "issued_certificates": issued_certificates.select_related("game", "owner").order_by("-issued_at")[:5],
        "issued_vouchers": issued_vouchers.select_related("quest_map").order_by("-updated_at")[:5],
        "recent_events": GameEventLog.objects.filter(game__host=request.user).select_related("game", "actor").order_by("-created_at")[:8],
    }
    return render(request, "games/dashboard.html", context)


@login_required
def game_list(request):
    current_filter = request.GET.get("filter", "")
    games = (
        Game.objects.filter(host=request.user)
        .select_related("treasure")
        .annotate(
            participation_count=Count("participations"),
            pending_participation_count=Count("participations", filter=Q(participations__status=GameParticipation.Status.REQUESTED)),
            hint_count=Count("hints", distinct=True),
            jigsaw_hint_count=Count("hints", filter=Q(hints__jigsaw_template__isnull=False), distinct=True),
            claim_count=Count("claims", distinct=True),
            submitted_claim_count=Count("claims", filter=Q(claims__status=TreasureClaim.Status.SUBMITTED), distinct=True),
            certificate_count=Count("certificates", distinct=True),
        )
        .order_by("-created_at")
    )
    if current_filter in [Game.Status.DRAFT, Game.Status.ANNOUNCED, Game.Status.IN_PROGRESS, Game.Status.COMPLETED]:
        games = games.filter(status=current_filter)
    elif current_filter == "pending":
        games = games.filter(pending_participation_count__gt=0)
    elif current_filter == "claims":
        games = games.filter(submitted_claim_count__gt=0)
    return render(request, "games/game_list.html", {"games": games, "current_filter": current_filter})


def _treasure_image_or_404(user, image_id):
    return get_object_or_404(TreasureImage, id=image_id, created_by=user)


@login_required
def treasure_image_list(request):
    images = TreasureImage.objects.filter(created_by=request.user).select_related("certificate_template").order_by("-created_at")
    return render(request, "games/treasure_image_list.html", {"images": images})


@login_required
def treasure_image_create(request):
    if request.method == "POST":
        form = TreasureImageForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.save(commit=False)
            image.created_by = request.user
            image.save()
            messages.success(request, "보물 이미지를 등록했습니다.")
            return redirect("games:treasure_image_detail", image_id=image.id)
    else:
        form = TreasureImageForm()
    return render(request, "games/treasure_image_form.html", {"form": form, "title": "보물 등록"})


@login_required
def treasure_image_detail(request, image_id):
    image = _treasure_image_or_404(request.user, image_id)
    return render(request, "games/treasure_image_detail.html", {"image": image})


@login_required
def treasure_image_update(request, image_id):
    image = _treasure_image_or_404(request.user, image_id)
    if request.method == "POST":
        form = TreasureImageForm(request.POST, request.FILES, instance=image)
        if form.is_valid():
            form.save()
            messages.success(request, "보물 이미지를 수정했습니다.")
            return redirect("games:treasure_image_detail", image_id=image.id)
    else:
        form = TreasureImageForm(instance=image)
    return render(request, "games/treasure_image_form.html", {"form": form, "title": "보물 수정", "image": image})


@login_required
@require_POST
def treasure_image_delete(request, image_id):
    image = _treasure_image_or_404(request.user, image_id)
    if hasattr(image, "certificate_template"):
        messages.error(request, "인증서에 연결된 보물 이미지는 삭제할 수 없습니다.")
        return redirect("games:treasure_image_detail", image_id=image.id)
    image.delete()
    messages.success(request, "보물 이미지를 삭제했습니다.")
    return redirect("games:treasure_image_list")


@login_required
def game_create(request):
    if request.method == "POST":
        game_form = GameForm(request.POST, request.FILES, prefix="game", user=request.user)
        if game_form.is_valid():
            jigsaw_template = game_form.cleaned_data["first_hint_jigsaw_template"]
            game = game_form.save(commit=False)
            game.host = request.user
            game.treasure = jigsaw_template.voucher
            game.save()
            hint = Hint(
                game=game,
                created_by=request.user,
                title=f"{jigsaw_template.title} 첫 번째 힌트",
                is_first_hint=True,
                status=Hint.Status.DRAFT,
            )
            jigsaw_services.copy_jigsaw_final_image_to_hint(jigsaw_template, hint)
            hint.save()
            messages.success(request, "퀘스트가 생성되었습니다.")
            return redirect("games:game_detail", game_id=game.id)
    else:
        game_form = GameForm(prefix="game", user=request.user)
    return render(request, "games/game_form.html", {"game_form": game_form})


@login_required
def game_detail(request, game_id):
    game = _host_game_or_404(request.user, game_id)
    first_hints = game.hints.filter(is_first_hint=True).order_by("-created_at")
    quest_map = first_hints.filter(jigsaw_template__isnull=False).select_related("jigsaw_template__voucher").first()
    quest_map = quest_map.jigsaw_template if quest_map else None
    quest_map_pieces = quest_map.pieces.order_by("row", "col", "piece_index") if quest_map else []
    participations = list(game.participations.select_related("explorer").order_by("-requested_at"))
    pending_hint_requests = {
        hint_request.participation_id: hint_request
        for hint_request in game.hint_requests.filter(status=HintRequest.Status.REQUESTED).order_by("requested_at", "id")
    }
    for participation in participations:
        participation.pending_hint_request = pending_hint_requests.get(participation.id)
    approved_participations = [
        participation
        for participation in sorted(participations, key=lambda item: (item.approved_at or item.requested_at, item.id))
        if participation.status == GameParticipation.Status.APPROVED
    ]
    can_create_first_hint = game.status in [Game.Status.DRAFT, Game.Status.ANNOUNCED] and not first_hints.exists()
    context = {
        "game": game,
        "quest_map": quest_map,
        "quest_map_pieces": quest_map_pieces,
        "participations": participations,
        "approved_participations": approved_participations,
        "first_hints": first_hints,
        "can_create_first_hint": can_create_first_hint,
        "can_start_game": (
            game.status == Game.Status.ANNOUNCED
            and game.approved_count >= 1
            and first_hints.exists()
        ),
        "hint_requests": game.hint_requests.select_related("participation__explorer", "response_hint").order_by("-requested_at"),
        "claims": game.claims.select_related(
            "participation__explorer",
            "verification__reference_photo",
            "verification__treasure_image",
        ).order_by("-created_at"),
        "certificates": game.certificates.select_related("owner", "treasure__treasure_image").order_by("-issued_at"),
        "issued_voucher": game.treasure if hasattr(game.treasure, "quest_map") else None,
        "events": game.event_logs.select_related("actor").order_by("-created_at")[:20],
    }
    return render(request, "games/game_detail.html", context)


@login_required
@require_POST
def game_announce(request, game_id):
    game = _host_game_or_404(request.user, game_id)
    try:
        services.announce_game(game, request.user)
        messages.success(request, "퀘스트가 공표되었습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=game.id)


@login_required
@require_POST
def game_start(request, game_id):
    game = _host_game_or_404(request.user, game_id)
    try:
        jigsaw_unlock_services.start_game(game, request.user)
        messages.success(request, "퀘스트가 시작되었습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=game.id)


@login_required
@require_POST
def participation_approve(request, participation_id):
    participation = get_object_or_404(GameParticipation.objects.select_related("game"), id=participation_id)
    _ensure_host_owns_game(request.user, participation.game)
    try:
        services.approve_participation(participation, request.user)
        piece_ids = [
            int(value)
            for value in request.POST.get("open_piece_ids", "").split(",")
            if value.strip().isdigit()
        ]
        if piece_ids:
            template = jigsaw_unlock_services.get_game_jigsaw_template(participation.game)
            pieces = JigsawHintPiece.objects.filter(template=template, id__in=piece_ids) if template else []
            for piece in pieces:
                jigsaw_unlock_services.unlock_piece_for_participation(
                    participation.game,
                    participation,
                    piece,
                    request.user,
                    JigsawPieceUnlock.UnlockReason.MANUAL,
                )
        messages.success(request, "참가를 승인했습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=participation.game_id)


@login_required
@require_POST
def participation_unlock_map_pieces(request, participation_id):
    participation = get_object_or_404(
        GameParticipation.objects.select_related("game", "explorer"),
        id=participation_id,
    )
    _ensure_host_owns_game(request.user, participation.game)
    try:
        if participation.status != GameParticipation.Status.APPROVED:
            raise ValidationError("승인된 참가자에게만 맵 조각을 추가 공개할 수 있습니다.")
        hint_request = (
            participation.hint_requests.filter(status=HintRequest.Status.REQUESTED)
            .order_by("requested_at", "id")
            .first()
        )
        if hint_request is None:
            raise ValidationError("처리할 추가 힌트 요청이 없습니다.")
        piece_ids = [
            int(value)
            for value in request.POST.get("open_piece_ids", "").split(",")
            if value.strip().isdigit()
        ]
        if not piece_ids:
            raise ValidationError("먼저 공개할 맵 조각을 Open 또는 Confirm 하세요.")
        template = jigsaw_unlock_services.get_game_jigsaw_template(participation.game)
        pieces = JigsawHintPiece.objects.filter(template=template, id__in=piece_ids) if template else []
        unlocked_count = 0
        for piece in pieces:
            _, created = JigsawPieceUnlock.objects.get_or_create(
                game=participation.game,
                participation=participation,
                piece=piece,
                defaults={
                    "template": template,
                    "unlocked_by": request.user,
                    "unlock_reason": JigsawPieceUnlock.UnlockReason.EXTRA_HINT,
                    "source_hint_request": hint_request,
                },
            )
            if created:
                unlocked_count += 1
        if unlocked_count == 0:
            raise ValidationError("새로 공개할 맵 조각이 없습니다.")
        hint_request.responded_by = request.user
        hint_request.responded_at = timezone.now()
        hint_request.status = HintRequest.Status.RESPONDED
        hint_request.save(update_fields=["responded_by", "responded_at", "status", "updated_at"])
        services.log_game_event(
            participation.game,
            request.user,
            GameEventLog.EventType.HINT_RESPONDED,
            f"{participation.explorer.username} Explorer에게 맵 조각 {unlocked_count}개가 추가 공개되었습니다.",
        )
        messages.success(request, f"{participation.explorer.username}에게 맵 조각 {unlocked_count}개를 추가 공개했습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=participation.game_id)


@login_required
@require_POST
def participation_reject(request, participation_id):
    participation = get_object_or_404(GameParticipation.objects.select_related("game"), id=participation_id)
    _ensure_host_owns_game(request.user, participation.game)
    try:
        services.reject_participation(participation, request.user)
        messages.success(request, "참가를 거절했습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=participation.game_id)


@login_required
def first_hint_create(request, game_id):
    game = _host_game_or_404(request.user, game_id)
    if game.status not in [Game.Status.DRAFT, Game.Status.ANNOUNCED]:
        messages.error(request, "첫 힌트는 퀘스트 시작 전 DRAFT 또는 ANNOUNCED 상태에서만 등록할 수 있습니다.")
        return redirect("games:game_detail", game_id=game.id)
    if game.hints.filter(is_first_hint=True).exists():
        messages.error(request, "첫 힌트는 퀘스트당 1개만 등록할 수 있습니다.")
        return redirect("games:game_detail", game_id=game.id)
    if request.method == "POST":
        form = HintForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            hint = form.save(commit=False)
            hint.game = game
            hint.created_by = request.user
            hint.is_first_hint = True
            jigsaw_template = form.cleaned_data.get("jigsaw_template")
            if jigsaw_template:
                jigsaw_services.copy_jigsaw_final_image_to_hint(jigsaw_template, hint)
            hint.save()
            messages.success(request, "첫 번째 힌트가 등록되었습니다. 퀘스트 시작 시 공개됩니다.")
            return redirect("games:game_detail", game_id=game.id)
    else:
        form = HintForm(initial={"title": "첫 번째 힌트", "hint_type": "TEXT"}, user=request.user)
    return render(request, "games/hint_form.html", {"form": form, "game": game, "title": "첫 번째 힌트 등록"})


@login_required
def jigsaw_hint_list(request):
    templates = JigsawHintTemplate.objects.filter(created_by=request.user).select_related("voucher").order_by("-created_at")
    return render(request, "games/jigsaw_hint_list.html", {"templates": templates})


@login_required
def jigsaw_hint_create(request):
    if request.method == "POST":
        form = JigsawHintTemplateForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            template = form.save(commit=False)
            template.created_by = request.user
            template.save()
            try:
                jigsaw_services.generate_jigsaw_pieces(template)
                messages.success(request, "보물지도가 생성되었습니다. 조각은 저장 즉시 자동 생성되었습니다.")
            except ValidationError as error:
                _handle_validation_error(request, error)
            return redirect("games:jigsaw_hint_detail", template_id=template.id)
    else:
        form = JigsawHintTemplateForm(user=request.user)
    return render(request, "games/jigsaw_hint_form.html", {"form": form})


def _jigsaw_template_or_404(user, template_id):
    return get_object_or_404(JigsawHintTemplate.objects.select_related("created_by", "voucher"), id=template_id, created_by=user)


@login_required
def jigsaw_hint_detail(request, template_id):
    template = _jigsaw_template_or_404(request.user, template_id)
    pieces = template.pieces.order_by("piece_index")
    return render(
        request,
        "games/jigsaw_hint_detail.html",
        {
            "template": template,
            "pieces": pieces,
            "can_delete_template": jigsaw_services.can_delete_jigsaw_template(template),
        },
    )


@login_required
@require_POST
def jigsaw_hint_generate(request, template_id):
    template = _jigsaw_template_or_404(request.user, template_id)
    messages.error(request, "조각 생성은 보물지도 저장 시 한 번만 자동 실행됩니다. 다시 생성하려면 삭제 후 새로 업로드하세요.")
    return redirect("games:jigsaw_hint_detail", template_id=template.id)


@login_required
@require_POST
def jigsaw_hint_select_piece(request, template_id, piece_id):
    template = _jigsaw_template_or_404(request.user, template_id)
    messages.error(request, "조각 선택 단계는 사용하지 않습니다.")
    return redirect("games:jigsaw_hint_detail", template_id=template.id)


@login_required
@require_POST
def jigsaw_hint_confirm(request, template_id):
    template = _jigsaw_template_or_404(request.user, template_id)
    messages.error(request, "선택 조각 확정 단계는 사용하지 않습니다. 보물지도는 저장 즉시 사용 가능 상태가 됩니다.")
    return redirect("games:jigsaw_hint_detail", template_id=template.id)


@login_required
@require_POST
def jigsaw_hint_archive(request, template_id):
    template = _jigsaw_template_or_404(request.user, template_id)
    messages.error(request, "보관 기능은 사용하지 않습니다. 미사용 보물지도는 삭제하세요.")
    return redirect("games:jigsaw_hint_detail", template_id=template.id)


@login_required
@require_POST
def jigsaw_hint_delete(request, template_id):
    template = _jigsaw_template_or_404(request.user, template_id)
    try:
        jigsaw_services.delete_jigsaw_template(template)
        messages.success(request, "보물지도를 삭제했습니다.")
        return redirect("games:jigsaw_hint_list")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:jigsaw_hint_detail", template_id=template.id)


@login_required
def hint_request_respond(request, hint_request_id):
    hint_request = get_object_or_404(
        HintRequest.objects.select_related("game", "participation__explorer"),
        id=hint_request_id,
    )
    _ensure_host_owns_game(request.user, hint_request.game)
    if request.method == "POST":
        form = HintResponseForm(request.POST, request.FILES)
        if form.is_valid():
            hint = form.save(commit=False)
            hint.game = hint_request.game
            hint.created_by = request.user
            try:
                services.respond_hint_request(hint_request, hint, request.user)
                piece_id = request.POST.get("jigsaw_piece")
                if piece_id:
                    piece = get_object_or_404(JigsawHintPiece, id=piece_id)
                    jigsaw_unlock_services.unlock_piece_for_participation(
                        hint_request.game,
                        hint_request.participation,
                        piece,
                        request.user,
                        JigsawPieceUnlock.UnlockReason.EXTRA_HINT,
                        source_hint=hint,
                        source_hint_request=hint_request,
                    )
                messages.success(request, "추가 힌트를 제공했습니다.")
                return redirect("games:game_detail", game_id=hint_request.game_id)
            except ValidationError as error:
                _handle_validation_error(request, error)
    else:
        form = HintResponseForm(initial={"title": "추가 힌트", "hint_type": "TEXT"})

    jigsaw_template = jigsaw_unlock_services.get_game_jigsaw_template(hint_request.game)
    jigsaw_pieces = []
    unlocked_piece_ids = set()
    if jigsaw_template and hint_request.participation_id:
        unlocked_piece_ids = set(
            JigsawPieceUnlock.objects.filter(
                game=hint_request.game,
                participation=hint_request.participation,
                template=jigsaw_template,
            ).values_list("piece_id", flat=True)
        )
        jigsaw_pieces = [
            {"piece": piece, "is_unlocked": piece.id in unlocked_piece_ids}
            for piece in jigsaw_template.pieces.order_by("row", "col", "piece_index")
        ]
    return render(
        request,
        "games/hint_response_form.html",
        {
            "form": form,
            "hint_request": hint_request,
            "jigsaw_template": jigsaw_template,
            "jigsaw_pieces": jigsaw_pieces,
            "has_locked_jigsaw_pieces": any(not item["is_unlocked"] for item in jigsaw_pieces),
        },
    )


@login_required
@require_POST
def claim_approve(request, claim_id):
    claim = get_object_or_404(TreasureClaim.objects.select_related("game", "participation__explorer"), id=claim_id)
    _ensure_host_owns_game(request.user, claim.game)
    try:
        services.approve_treasure_claim(claim, request.user)
        messages.success(request, "발견 신고를 승인하고 인증서를 발급했습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=claim.game_id)


@login_required
@require_POST
def claim_reject(request, claim_id):
    claim = get_object_or_404(TreasureClaim.objects.select_related("game"), id=claim_id)
    _ensure_host_owns_game(request.user, claim.game)
    try:
        services.reject_treasure_claim(claim, request.user)
        messages.success(request, "발견 신고를 거절했습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=claim.game_id)


@login_required
def certificate_list(request):
    if request.method == "POST":
        treasure_form = TreasureForm(request.POST, request.FILES, user=request.user)
        if treasure_form.is_valid():
            treasure = treasure_form.save(commit=False)
            treasure.created_by = request.user
            treasure.save()
            messages.success(request, "인증서/보상 정보를 만들었습니다. 이제 새 퀘스트 만들기에서 선택할 수 있습니다.")
            return redirect("games:certificate_list")
    else:
        treasure_form = TreasureForm(user=request.user)
    treasures = (
        Treasure.objects.filter(Q(created_by=request.user) | Q(game__host=request.user))
        .select_related("game", "treasure_image", "quest_map")
        .distinct()
        .order_by("-created_at")
    )
    certificates = (
        TreasureCertificate.objects.filter(game__host=request.user)
        .select_related("game", "treasure", "owner")
        .order_by("-issued_at")
    )
    return render(
        request,
        "games/certificate_list.html",
        {
            "certificates": certificates,
            "treasure_form": treasure_form,
            "treasures": treasures,
        },
    )


@login_required
@require_POST
def certificate_redeem(request, certificate_id):
    certificate = get_object_or_404(TreasureCertificate.objects.select_related("game"), id=certificate_id)
    _ensure_host_owns_game(request.user, certificate.game)
    try:
        services.redeem_certificate(certificate, request.user)
        messages.success(request, "인증서를 사용 완료 처리했습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:certificate_list")


@login_required
@require_POST
def game_complete(request, game_id):
    game = _host_game_or_404(request.user, game_id)
    try:
        services.complete_game(game, request.user, reason="Host 수동 종료")
        messages.success(request, "퀘스트를 종료했습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=game.id)


@login_required
@require_POST
def game_cancel(request, game_id):
    game = _host_game_or_404(request.user, game_id)
    try:
        services.cancel_game(game, request.user, reason="Host 취소")
        messages.success(request, "퀘스트를 취소했습니다.")
    except ValidationError as error:
        _handle_validation_error(request, error)
    return redirect("games:game_detail", game_id=game.id)

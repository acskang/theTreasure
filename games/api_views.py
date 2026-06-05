from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import permissions, status
from rest_framework.authtoken.models import Token
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from . import jigsaw_unlock_services, services, treasure_verification_services
from .models import Game, GameParticipation, Hint, TreasureCertificate
from .serializers import (
    AudienceEventSerializer,
    AudienceStatusSerializer,
    CertificateSerializer,
    GameDetailSerializer,
    GameSummarySerializer,
    HintRequestCreateSerializer,
    HintSerializer,
    JigsawBoardSerializer,
    JoinResponseSerializer,
    LoginSerializer,
    ParticipationSerializer,
    TreasureClaimCreateSerializer,
)


class AuthLoginAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="Android 로그인",
        description="username/password로 로그인하고 DRF Token을 발급합니다.",
        request=LoginSerializer,
        responses={200: OpenApiResponse(description="token과 사용자 요약")},
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key, "user": {"id": user.id, "username": user.username}})


class GameListAPIView(APIView):
    @extend_schema(
        summary="Quest Board 목록",
        description="ANNOUNCED 또는 IN_PROGRESS 상태의 퀘스트 목록을 반환합니다.",
        responses={200: GameSummarySerializer(many=True)},
    )
    def get(self, request):
        games = (
            Game.objects.filter(status__in=[Game.Status.ANNOUNCED, Game.Status.IN_PROGRESS])
            .select_related("host", "treasure")
            .order_by("-announced_at", "-created_at")
        )
        return Response(GameSummarySerializer(games, many=True, context={"request": request}).data)


class GameDetailAPIView(APIView):
    @extend_schema(
        summary="퀘스트 상세",
        description="퀘스트 상세와 내 참가 상태, 내 인증서 요약을 반환합니다.",
        responses={200: GameDetailSerializer},
    )
    def get(self, request, game_id):
        game = get_object_or_404(
            Game.objects.select_related("host", "treasure").filter(
                status__in=[Game.Status.ANNOUNCED, Game.Status.IN_PROGRESS, Game.Status.COMPLETED]
            ),
            id=game_id,
        )
        return Response(GameDetailSerializer(game, context={"request": request}).data)


class JoinGameAPIView(APIView):
    @extend_schema(
        summary="퀘스트 참가 신청",
        description="FIRST_COME은 정원 내 즉시 승인, APPROVAL은 REQUESTED로 신청합니다.",
        request=None,
        responses={200: JoinResponseSerializer},
    )
    def post(self, request, game_id):
        game = get_object_or_404(Game, id=game_id)
        try:
            participation = services.join_game(game, request.user)
        except ValidationError as error:
            return Response({"message": "; ".join(error.messages)}, status=status.HTTP_400_BAD_REQUEST)
        message = "참가가 확정되었습니다." if participation.status == GameParticipation.Status.APPROVED else "참가 신청이 접수되었습니다."
        data = {"participation_id": participation.id, "status": participation.status, "message": message}
        return Response(JoinResponseSerializer(data).data)


class MyParticipationAPIView(APIView):
    @extend_schema(
        summary="내 참가 상태",
        description="현재 로그인 사용자의 퀘스트 참가 상태를 반환합니다.",
        responses={200: ParticipationSerializer},
    )
    def get(self, request, game_id):
        participation = get_object_or_404(GameParticipation, game_id=game_id, explorer=request.user)
        return Response(ParticipationSerializer(participation).data)


def _approved_participation_or_404(game_id, user):
    return get_object_or_404(
        GameParticipation,
        game_id=game_id,
        explorer=user,
        status=GameParticipation.Status.APPROVED,
    )


class HintListAPIView(APIView):
    @extend_schema(
        summary="내 힌트 목록",
        description="승인된 Explorer에게 공개 공통 힌트와 본인 개인 힌트만 반환합니다.",
        responses={200: HintSerializer(many=True)},
    )
    def get(self, request, game_id):
        participation = _approved_participation_or_404(game_id, request.user)
        hints = Hint.objects.filter(
            game_id=game_id,
            status=Hint.Status.PUBLISHED,
        ).filter(Q(target_participation__isnull=True) | Q(target_participation=participation)).order_by("published_at")
        return Response(HintSerializer(hints, many=True, context={"request": request}).data)


class JigsawBoardAPIView(APIView):
    @extend_schema(
        summary="직소퍼즐 힌트판",
        description="승인된 Explorer 기준으로 공개된 직소퍼즐 조각과 잠긴 조각을 반환합니다.",
        responses={200: JigsawBoardSerializer},
    )
    def get(self, request, game_id):
        participation = _approved_participation_or_404(game_id, request.user)
        data = jigsaw_unlock_services.get_jigsaw_board_for_participation(
            participation.game,
            participation,
            request=request,
        )
        return Response(JigsawBoardSerializer(data).data)


class HintRequestCreateAPIView(APIView):
    @extend_schema(
        summary="추가 힌트 요청",
        description="승인된 Explorer가 Host에게 추가 힌트를 요청합니다.",
        request=HintRequestCreateSerializer,
        responses={201: HintRequestCreateSerializer},
    )
    def post(self, request, game_id):
        participation = _approved_participation_or_404(game_id, request.user)
        serializer = HintRequestCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        hint_request = services.request_hint(participation.game, participation, serializer.validated_data["request_message"])
        return Response(HintRequestCreateSerializer(hint_request).data, status=status.HTTP_201_CREATED)


class TreasureClaimCreateAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        summary="보물 발견 신고",
        description="승인된 Explorer가 발견 신고 메시지와 인증 사진을 multipart로 제출합니다.",
        request=TreasureClaimCreateSerializer,
        responses={201: TreasureClaimCreateSerializer},
    )
    def post(self, request, game_id):
        participation = _approved_participation_or_404(game_id, request.user)
        serializer = TreasureClaimCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        try:
            claim = services.submit_treasure_claim(
                participation.game,
                participation,
                serializer.validated_data["claim_message"],
                serializer.validated_data["claim_image"],
            )
            verification = treasure_verification_services.run_claim_photo_verification(claim, actor=request.user)
            treasure_verification_services.auto_approve_claim_if_match(claim, verification)
            claim.refresh_from_db()
        except ValidationError as error:
            return Response({"message": "; ".join(error.messages)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(TreasureClaimCreateSerializer(claim, context={"request": request}).data, status=status.HTTP_201_CREATED)


class CertificateListAPIView(APIView):
    @extend_schema(
        summary="내 인증서 목록",
        description="현재 로그인 사용자가 소유한 Treasure Certificate 목록을 반환합니다.",
        responses={200: CertificateSerializer(many=True)},
    )
    def get(self, request):
        certificates = TreasureCertificate.objects.filter(owner=request.user).select_related("game", "treasure").order_by("-issued_at")
        return Response(CertificateSerializer(certificates, many=True).data)


def _audience_game_or_404(game_id):
    return get_object_or_404(Game.objects.filter(audience_enabled=True).select_related("treasure"), id=game_id)


class AudienceStatusAPIView(APIView):
    @extend_schema(
        summary="Audience 진행 상태",
        description="Audience 허용 퀘스트의 진행 상태 요약을 반환합니다.",
        responses={200: AudienceStatusSerializer},
    )
    def get(self, request, game_id):
        game = _audience_game_or_404(game_id)
        data = {
            "game_id": game.id,
            "title": game.title,
            "status": game.status,
            "approved_count": game.approved_count,
            "max_explorers": game.max_explorers,
            "first_hint_published": game.hints.filter(is_first_hint=True, status=Hint.Status.PUBLISHED).exists(),
            "claim_submitted_count": game.claims.count(),
            "certificate_issued": game.certificates.exists(),
            "completed_at": game.completed_at,
        }
        return Response(AudienceStatusSerializer(data).data)


class AudienceEventsAPIView(APIView):
    @extend_schema(
        summary="Audience 이벤트 로그",
        description="Audience 허용 퀘스트의 이벤트 로그를 시간순으로 반환합니다.",
        responses={200: AudienceEventSerializer(many=True)},
    )
    def get(self, request, game_id):
        game = _audience_game_or_404(game_id)
        events = game.event_logs.order_by("created_at")
        return Response(AudienceEventSerializer(events, many=True).data)

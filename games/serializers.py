from django.contrib.auth import authenticate
from django.core.exceptions import ObjectDoesNotExist
from drf_spectacular.utils import extend_schema_field
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers

from .models import Game, GameEventLog, GameParticipation, Hint, HintRequest, TreasureCertificate, TreasureClaim


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["username"], password=attrs["password"])
        if user is None:
            raise serializers.ValidationError("아이디 또는 비밀번호가 올바르지 않습니다.")
        attrs["user"] = user
        return attrs


class UserSummarySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()


class GameSummarySerializer(serializers.ModelSerializer):
    host_nickname = serializers.CharField(source="host.username", read_only=True)
    treasure_title = serializers.CharField(source="treasure.title", read_only=True)
    approved_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Game
        fields = (
            "id",
            "title",
            "description",
            "host_nickname",
            "treasure_title",
            "status",
            "participation_type",
            "max_explorers",
            "approved_count",
            "audience_enabled",
            "announced_at",
        )


class GameDetailSerializer(GameSummarySerializer):
    first_hint_published = serializers.SerializerMethodField()
    my_participation_status = serializers.SerializerMethodField()
    my_certificate = serializers.SerializerMethodField()

    class Meta(GameSummarySerializer.Meta):
        fields = GameSummarySerializer.Meta.fields + (
            "first_hint_published",
            "my_participation_status",
            "my_certificate",
        )

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_first_hint_published(self, obj):
        return obj.hints.filter(is_first_hint=True, status=Hint.Status.PUBLISHED).exists()

    @extend_schema_field(OpenApiTypes.STR)
    def get_my_participation_status(self, obj):
        user = self.context["request"].user
        participation = obj.participations.filter(explorer=user).first()
        return participation.status if participation else None

    @extend_schema_field(OpenApiTypes.OBJECT)
    def get_my_certificate(self, obj):
        user = self.context["request"].user
        certificate = obj.certificates.filter(owner=user).first()
        if not certificate:
            return None
        return {
            "id": certificate.id,
            "certificate_code": certificate.certificate_code,
            "status": certificate.status,
        }


class ParticipationSerializer(serializers.ModelSerializer):
    game_id = serializers.IntegerField(source="game.id", read_only=True)

    class Meta:
        model = GameParticipation
        fields = ("id", "game_id", "status", "requested_at", "approved_at")


class JoinResponseSerializer(serializers.Serializer):
    participation_id = serializers.IntegerField()
    status = serializers.CharField()
    message = serializers.CharField()


class HintSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    is_personal = serializers.SerializerMethodField()

    class Meta:
        model = Hint
        fields = ("id", "title", "content_text", "image_url", "hint_type", "is_first_hint", "is_personal", "published_at")

    @extend_schema_field(OpenApiTypes.URI)
    def get_image_url(self, obj):
        if not obj.image:
            return None
        request = self.context.get("request")
        url = obj.image.url
        return request.build_absolute_uri(url) if request else url

    @extend_schema_field(OpenApiTypes.BOOL)
    def get_is_personal(self, obj):
        return obj.target_participation_id is not None


class JigsawBoardPieceSerializer(serializers.Serializer):
    piece_id = serializers.IntegerField()
    row = serializers.IntegerField()
    col = serializers.IntegerField()
    piece_index = serializers.IntegerField()
    is_unlocked = serializers.BooleanField()
    image_url = serializers.URLField(allow_null=True)


class JigsawBoardSerializer(serializers.Serializer):
    game_id = serializers.IntegerField()
    template_id = serializers.IntegerField(allow_null=True)
    grid_size = serializers.IntegerField(allow_null=True)
    total_pieces = serializers.IntegerField()
    unlocked_count = serializers.IntegerField()
    pieces = JigsawBoardPieceSerializer(many=True)


class HintRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = HintRequest
        fields = ("id", "status", "request_message", "requested_at")
        read_only_fields = ("id", "status", "requested_at")


class TreasureClaimCreateSerializer(serializers.ModelSerializer):
    claim_image_url = serializers.SerializerMethodField()
    verification = serializers.SerializerMethodField()
    certificate = serializers.SerializerMethodField()

    class Meta:
        model = TreasureClaim
        fields = (
            "id",
            "status",
            "claim_message",
            "claim_image",
            "claim_image_url",
            "verification",
            "certificate",
            "created_at",
        )
        read_only_fields = ("id", "status", "claim_image_url", "verification", "certificate", "created_at")
        extra_kwargs = {"claim_image": {"write_only": True}}

    @extend_schema_field(OpenApiTypes.URI)
    def get_claim_image_url(self, obj):
        if not obj.claim_image:
            return None
        request = self.context.get("request")
        url = obj.claim_image.url
        return request.build_absolute_uri(url) if request else url

    def validate_claim_image(self, image):
        if image.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("이미지 파일은 5MB 이하만 업로드할 수 있습니다.")
        return image

    @extend_schema_field(OpenApiTypes.OBJECT)
    def get_verification(self, obj):
        try:
            verification = obj.verification
        except ObjectDoesNotExist:
            return None
        messages = {
            "MATCH": "보물찾기 성공입니다.",
            "UNCERTAIN": "Host가 확인 중입니다.",
            "NOT_MATCH": "자동 확인이 어렵습니다. Host 검토가 필요합니다.",
        }
        return {
            "decision": verification.decision,
            "similarity_score": verification.similarity_score,
            "message": messages.get(verification.decision, "Host가 확인 중입니다."),
        }

    @extend_schema_field(OpenApiTypes.OBJECT)
    def get_certificate(self, obj):
        try:
            certificate = obj.certificate
        except ObjectDoesNotExist:
            return None
        return {
            "id": certificate.id,
            "certificate_code": certificate.certificate_code,
            "status": certificate.status,
        }


class CertificateSerializer(serializers.ModelSerializer):
    game_title = serializers.CharField(source="game.title", read_only=True)
    treasure_title = serializers.CharField(source="treasure.title", read_only=True)

    class Meta:
        model = TreasureCertificate
        fields = (
            "id",
            "game_title",
            "treasure_title",
            "certificate_code",
            "status",
            "issued_at",
            "expires_at",
        )


class AudienceStatusSerializer(serializers.Serializer):
    game_id = serializers.IntegerField()
    title = serializers.CharField()
    status = serializers.CharField()
    approved_count = serializers.IntegerField()
    max_explorers = serializers.IntegerField()
    first_hint_published = serializers.BooleanField()
    claim_submitted_count = serializers.IntegerField()
    certificate_issued = serializers.BooleanField()
    completed_at = serializers.DateTimeField(allow_null=True)


class AudienceEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameEventLog
        fields = ("id", "event_type", "message", "created_at")

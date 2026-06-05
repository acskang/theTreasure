from django.contrib import admin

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
    TreasureClaimVerification,
    TreasureImage,
    TreasureReferencePhoto,
)


@admin.register(Treasure)
class TreasureAdmin(admin.ModelAdmin):
    list_display = ("title", "treasure_image", "estimated_value", "expires_days", "created_at")
    search_fields = ("title", "description")


@admin.register(TreasureImage)
class TreasureImageAdmin(admin.ModelAdmin):
    list_display = ("title", "created_by", "created_at", "updated_at")
    search_fields = ("title", "note", "created_by__username")


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ("title", "host", "status", "participation_type", "max_explorers", "audience_enabled", "created_at")
    search_fields = ("title", "description", "host__username")
    list_filter = ("status", "participation_type", "audience_enabled")


@admin.register(GameParticipation)
class GameParticipationAdmin(admin.ModelAdmin):
    list_display = ("game", "explorer", "status", "requested_at", "approved_at")
    search_fields = ("game__title", "explorer__username")
    list_filter = ("status",)


@admin.register(Hint)
class HintAdmin(admin.ModelAdmin):
    list_display = ("game", "title", "status", "hint_type", "is_first_hint", "target_participation", "published_at")
    search_fields = ("game__title", "title", "content_text")
    list_filter = ("status", "hint_type", "is_first_hint")


@admin.register(JigsawHintTemplate)
class JigsawHintTemplateAdmin(admin.ModelAdmin):
    list_display = ("title", "voucher", "created_by", "grid_size", "status", "created_at", "updated_at")
    search_fields = ("title", "voucher__title", "created_by__username")
    list_filter = ("status", "grid_size")


@admin.register(JigsawHintPiece)
class JigsawHintPieceAdmin(admin.ModelAdmin):
    list_display = ("template", "piece_index", "row", "col", "created_at")
    search_fields = ("template__title",)
    list_filter = ("template__grid_size",)


@admin.register(JigsawPieceUnlock)
class JigsawPieceUnlockAdmin(admin.ModelAdmin):
    list_display = ("game", "participation", "piece", "unlock_reason", "unlocked_by", "unlocked_at")
    search_fields = ("game__title", "participation__explorer__username", "template__title")
    list_filter = ("unlock_reason", "template__grid_size")
    readonly_fields = ("unlocked_at", "created_at")


@admin.register(HintRequest)
class HintRequestAdmin(admin.ModelAdmin):
    list_display = ("game", "participation", "status", "requested_at", "responded_at")
    search_fields = ("game__title", "participation__explorer__username", "request_message")
    list_filter = ("status",)


@admin.register(TreasureClaim)
class TreasureClaimAdmin(admin.ModelAdmin):
    list_display = ("game", "participation", "status", "reviewed_by", "created_at", "reviewed_at")
    search_fields = ("game__title", "participation__explorer__username", "claim_message")
    list_filter = ("status",)


@admin.register(TreasureReferencePhoto)
class TreasureReferencePhotoAdmin(admin.ModelAdmin):
    list_display = ("game", "treasure", "uploaded_by", "is_active", "created_at", "updated_at")
    search_fields = ("game__title", "treasure__title", "uploaded_by__username", "note")
    list_filter = ("is_active",)


@admin.register(TreasureClaimVerification)
class TreasureClaimVerificationAdmin(admin.ModelAdmin):
    list_display = ("claim", "decision", "similarity_score", "method", "created_at", "updated_at")
    search_fields = ("claim__game__title", "claim__participation__explorer__username", "method")
    list_filter = ("decision", "method")


@admin.register(TreasureCertificate)
class TreasureCertificateAdmin(admin.ModelAdmin):
    list_display = ("certificate_code", "game", "owner", "status", "issued_at", "expires_at", "redeemed_at")
    search_fields = ("certificate_code", "game__title", "owner__username")
    list_filter = ("status",)


@admin.register(GameEventLog)
class GameEventLogAdmin(admin.ModelAdmin):
    list_display = ("game", "actor", "event_type", "created_at")
    search_fields = ("game__title", "actor__username", "message")
    list_filter = ("event_type",)
    readonly_fields = ("created_at",)

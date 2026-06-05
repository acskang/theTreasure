from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models


def validate_image_size(image):
    max_size = 5 * 1024 * 1024
    if image.size > max_size:
        raise ValidationError("이미지 파일은 5MB 이하만 업로드할 수 있습니다.")


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Treasure(TimeStampedModel):
    title = models.CharField(max_length=200)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="created_treasures",
        null=True,
        blank=True,
    )
    treasure_image = models.OneToOneField(
        "TreasureImage",
        on_delete=models.PROTECT,
        related_name="certificate_template",
        null=True,
        blank=True,
    )
    description = models.TextField()
    estimated_value = models.PositiveIntegerField(null=True, blank=True)
    expires_days = models.PositiveIntegerField(default=7)
    certificate_image = models.ImageField(
        upload_to="certificates/templates/",
        null=True,
        blank=True,
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"]), validate_image_size],
    )

    def __str__(self):
        return self.title


class TreasureImage(TimeStampedModel):
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="treasure_images",
    )
    title = models.CharField(max_length=200)
    image = models.ImageField(
        upload_to="treasures/images/",
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"]), validate_image_size],
    )
    note = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Game(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ANNOUNCED = "ANNOUNCED", "Announced"
        IN_PROGRESS = "IN_PROGRESS", "In progress"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    class ParticipationType(models.TextChoices):
        APPROVAL = "APPROVAL", "Approval"
        FIRST_COME = "FIRST_COME", "First come"

    host = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="hosted_games")
    treasure = models.OneToOneField(Treasure, on_delete=models.CASCADE, related_name="game")
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    participation_type = models.CharField(max_length=20, choices=ParticipationType.choices)
    max_explorers = models.PositiveIntegerField(default=1)
    audience_enabled = models.BooleanField(default=True)
    started_at = models.DateTimeField(null=True, blank=True)
    announced_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.title

    @property
    def approved_count(self):
        return self.participations.filter(status=GameParticipation.Status.APPROVED).count()


class GameParticipation(TimeStampedModel):
    class Status(models.TextChoices):
        REQUESTED = "REQUESTED", "Requested"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="participations")
    explorer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="game_participations")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    requested_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["game", "explorer"], name="unique_game_explorer_participation"),
        ]

    def __str__(self):
        return f"{self.game} - {self.explorer} ({self.status})"


class Hint(TimeStampedModel):
    class HintType(models.TextChoices):
        TEXT = "TEXT", "Text"
        IMAGE = "IMAGE", "Image"
        TEXT_IMAGE = "TEXT_IMAGE", "Text and image"

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        PUBLISHED = "PUBLISHED", "Published"
        ARCHIVED = "ARCHIVED", "Archived"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="hints")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_hints")
    target_participation = models.ForeignKey(
        GameParticipation,
        on_delete=models.CASCADE,
        related_name="personal_hints",
        null=True,
        blank=True,
    )
    jigsaw_template = models.ForeignKey(
        "JigsawHintTemplate",
        on_delete=models.SET_NULL,
        related_name="hints",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=200)
    content_text = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="hints/",
        null=True,
        blank=True,
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"]), validate_image_size],
    )
    hint_type = models.CharField(max_length=20, choices=HintType.choices, default=HintType.TEXT)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    is_first_hint = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.game} - {self.title}"


class JigsawHintTemplate(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        GENERATED = "GENERATED", "Generated"
        CONFIRMED = "CONFIRMED", "Confirmed"
        ARCHIVED = "ARCHIVED", "Archived"

    class GridSize(models.IntegerChoices):
        THREE = 3, "3x3"
        FOUR = 4, "4x4"
        FIVE = 5, "5x5"
        SIX = 6, "6x6"

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="jigsaw_hint_templates",
    )
    voucher = models.OneToOneField(
        Treasure,
        on_delete=models.PROTECT,
        related_name="quest_map",
        null=True,
        blank=True,
    )
    title = models.CharField(max_length=200)
    original_image = models.ImageField(
        upload_to="jigsaw/originals/",
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"]), validate_image_size],
    )
    cropped_image = models.ImageField(upload_to="jigsaw/cropped/", null=True, blank=True)
    grid_size = models.PositiveSmallIntegerField(choices=GridSize.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)

    def __str__(self):
        return f"{self.title} ({self.status})"


class JigsawHintPiece(models.Model):
    template = models.ForeignKey(JigsawHintTemplate, on_delete=models.CASCADE, related_name="pieces")
    row = models.PositiveSmallIntegerField()
    col = models.PositiveSmallIntegerField()
    piece_index = models.PositiveSmallIntegerField()
    image = models.ImageField(upload_to="jigsaw/pieces/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["template", "row", "col"], name="unique_jigsaw_piece_position"),
            models.UniqueConstraint(fields=["template", "piece_index"], name="unique_jigsaw_piece_index"),
        ]
        ordering = ["piece_index"]

    def __str__(self):
        return f"{self.template} #{self.piece_index}"


class JigsawPieceUnlock(models.Model):
    class UnlockReason(models.TextChoices):
        FIRST_HINT = "FIRST_HINT", "First hint"
        EXTRA_HINT = "EXTRA_HINT", "Extra hint"
        MANUAL = "MANUAL", "Manual"
        SYSTEM = "SYSTEM", "System"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="jigsaw_piece_unlocks")
    participation = models.ForeignKey(GameParticipation, on_delete=models.CASCADE, related_name="jigsaw_piece_unlocks")
    template = models.ForeignKey(JigsawHintTemplate, on_delete=models.CASCADE, related_name="piece_unlocks")
    piece = models.ForeignKey(JigsawHintPiece, on_delete=models.CASCADE, related_name="unlocks")
    unlocked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="jigsaw_piece_unlocks",
    )
    unlock_reason = models.CharField(max_length=20, choices=UnlockReason.choices)
    source_hint = models.ForeignKey(
        "Hint",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="jigsaw_piece_unlocks",
    )
    source_hint_request = models.ForeignKey(
        "HintRequest",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="jigsaw_piece_unlocks",
    )
    unlocked_at = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["game", "participation", "piece"], name="unique_jigsaw_piece_unlock"),
        ]
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.game} - {self.participation} - {self.piece}"


class HintRequest(TimeStampedModel):
    class Status(models.TextChoices):
        REQUESTED = "REQUESTED", "Requested"
        RESPONDED = "RESPONDED", "Responded"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="hint_requests")
    participation = models.ForeignKey(GameParticipation, on_delete=models.CASCADE, related_name="hint_requests")
    request_message = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    response_hint = models.ForeignKey(Hint, on_delete=models.SET_NULL, null=True, blank=True, related_name="responses")
    responded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="responded_hint_requests",
    )
    requested_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.game} - {self.participation.explorer} ({self.status})"


class TreasureClaim(TimeStampedModel):
    class Status(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="claims")
    participation = models.ForeignKey(GameParticipation, on_delete=models.CASCADE, related_name="claims")
    claim_message = models.TextField()
    claim_image = models.ImageField(
        upload_to="claims/",
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"]), validate_image_size],
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_claims",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.game} - {self.participation.explorer} ({self.status})"


class TreasureReferencePhoto(TimeStampedModel):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="reference_photos")
    treasure = models.ForeignKey(Treasure, on_delete=models.CASCADE, related_name="reference_photos")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="treasure_reference_photos",
    )
    image = models.ImageField(
        upload_to="treasures/reference/",
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "gif", "webp"]), validate_image_size],
    )
    note = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.game} 기준 사진 ({'active' if self.is_active else 'inactive'})"


class TreasureClaimVerification(TimeStampedModel):
    class Decision(models.TextChoices):
        MATCH = "MATCH", "Match"
        NOT_MATCH = "NOT_MATCH", "Not match"
        UNCERTAIN = "UNCERTAIN", "Uncertain"

    claim = models.OneToOneField(TreasureClaim, on_delete=models.CASCADE, related_name="verification")
    reference_photo = models.ForeignKey(
        TreasureReferencePhoto,
        on_delete=models.SET_NULL,
        related_name="claim_verifications",
        null=True,
        blank=True,
    )
    treasure_image = models.ForeignKey(
        TreasureImage,
        on_delete=models.SET_NULL,
        related_name="claim_verifications",
        null=True,
        blank=True,
    )
    method = models.CharField(max_length=50)
    similarity_score = models.FloatField(null=True, blank=True)
    decision = models.CharField(max_length=20, choices=Decision.choices)
    threshold_match = models.FloatField(default=0.82)
    threshold_uncertain = models.FloatField(default=0.65)
    detail = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.claim} - {self.decision}"


class TreasureCertificate(TimeStampedModel):
    class Status(models.TextChoices):
        ISSUED = "ISSUED", "Issued"
        REDEEMED = "REDEEMED", "Redeemed"
        EXPIRED = "EXPIRED", "Expired"
        CANCELLED = "CANCELLED", "Cancelled"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="certificates")
    treasure = models.ForeignKey(Treasure, on_delete=models.CASCADE, related_name="certificates")
    claim = models.OneToOneField(TreasureClaim, on_delete=models.CASCADE, related_name="certificate")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="treasure_certificates")
    certificate_code = models.CharField(max_length=64, unique=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ISSUED)
    issued_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    redeemed_at = models.DateTimeField(null=True, blank=True)
    redeemed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="redeemed_certificates",
    )

    def __str__(self):
        return f"{self.certificate_code} - {self.owner}"


class GameEventLog(models.Model):
    class EventType(models.TextChoices):
        GAME_ANNOUNCED = "GAME_ANNOUNCED", "Game announced"
        GAME_STARTED = "GAME_STARTED", "Game started"
        PARTICIPATION_REQUESTED = "PARTICIPATION_REQUESTED", "Participation requested"
        PARTICIPATION_APPROVED = "PARTICIPATION_APPROVED", "Participation approved"
        PARTICIPATION_REJECTED = "PARTICIPATION_REJECTED", "Participation rejected"
        FIRST_HINT_PUBLISHED = "FIRST_HINT_PUBLISHED", "First hint published"
        HINT_REQUESTED = "HINT_REQUESTED", "Hint requested"
        HINT_RESPONDED = "HINT_RESPONDED", "Hint responded"
        TREASURE_CLAIM_SUBMITTED = "TREASURE_CLAIM_SUBMITTED", "Treasure claim submitted"
        TREASURE_CLAIM_APPROVED = "TREASURE_CLAIM_APPROVED", "Treasure claim approved"
        TREASURE_REFERENCE_PHOTO_UPLOADED = "TREASURE_REFERENCE_PHOTO_UPLOADED", "Treasure reference photo uploaded"
        TREASURE_CLAIM_AUTO_VERIFIED = "TREASURE_CLAIM_AUTO_VERIFIED", "Treasure claim auto verified"
        TREASURE_CLAIM_AUTO_APPROVED = "TREASURE_CLAIM_AUTO_APPROVED", "Treasure claim auto approved"
        TREASURE_CLAIM_VERIFICATION_UNCERTAIN = "TREASURE_CLAIM_VERIFICATION_UNCERTAIN", "Treasure claim verification uncertain"
        TREASURE_CLAIM_VERIFICATION_FAILED = "TREASURE_CLAIM_VERIFICATION_FAILED", "Treasure claim verification failed"
        TREASURE_CERTIFICATE_ISSUED = "TREASURE_CERTIFICATE_ISSUED", "Treasure certificate issued"
        TREASURE_CERTIFICATE_REDEEMED = "TREASURE_CERTIFICATE_REDEEMED", "Treasure certificate redeemed"
        GAME_COMPLETED = "GAME_COMPLETED", "Game completed"
        GAME_CANCELLED = "GAME_CANCELLED", "Game cancelled"

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="event_logs")
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="game_event_logs",
    )
    event_type = models.CharField(max_length=50, choices=EventType.choices)
    message = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.game} - {self.event_type}"

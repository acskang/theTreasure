import secrets

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import (
    Game,
    GameEventLog,
    GameParticipation,
    Hint,
    HintRequest,
    TreasureCertificate,
    TreasureClaim,
)


def log_game_event(game, actor, event_type, message, metadata=None):
    return GameEventLog.objects.create(
        game=game,
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        event_type=event_type,
        message=message,
        metadata=metadata or {},
    )


@transaction.atomic
def announce_game(game, actor):
    if game.status != Game.Status.DRAFT:
        raise ValidationError("DRAFT 상태의 퀘스트만 공표할 수 있습니다.")
    game.status = Game.Status.ANNOUNCED
    game.announced_at = timezone.now()
    game.save(update_fields=["status", "announced_at", "updated_at"])
    log_game_event(game, actor, GameEventLog.EventType.GAME_ANNOUNCED, "퀘스트가 공표되었습니다.")
    return game


@transaction.atomic
def join_game(game, explorer):
    if game.status != Game.Status.ANNOUNCED:
        raise ValidationError("ANNOUNCED 상태의 퀘스트만 참가 신청할 수 있습니다.")

    participation, created = GameParticipation.objects.get_or_create(
        game=game,
        explorer=explorer,
        defaults={"status": GameParticipation.Status.REQUESTED},
    )
    if not created:
        return participation

    if game.participation_type == Game.ParticipationType.FIRST_COME:
        if game.approved_count >= game.max_explorers:
            raise ValidationError("참가 정원이 마감되었습니다.")
        participation.status = GameParticipation.Status.APPROVED
        participation.approved_at = timezone.now()
        participation.save(update_fields=["status", "approved_at", "updated_at"])
        log_game_event(
            game,
            explorer,
            GameEventLog.EventType.PARTICIPATION_APPROVED,
            f"{explorer.username} Explorer가 참가 확정되었습니다.",
        )
    else:
        log_game_event(
            game,
            explorer,
            GameEventLog.EventType.PARTICIPATION_REQUESTED,
            f"{explorer.username} Explorer가 참가 신청했습니다.",
        )
    return participation


@transaction.atomic
def approve_participation(participation, actor):
    if participation.status != GameParticipation.Status.REQUESTED:
        raise ValidationError("REQUESTED 상태의 참가만 승인할 수 있습니다.")
    game = participation.game
    if game.status != Game.Status.ANNOUNCED:
        raise ValidationError("ANNOUNCED 상태의 퀘스트에서만 참가를 승인할 수 있습니다.")
    if game.approved_count >= game.max_explorers:
        raise ValidationError("참가 정원이 마감되었습니다.")
    participation.status = GameParticipation.Status.APPROVED
    participation.approved_at = timezone.now()
    participation.save(update_fields=["status", "approved_at", "updated_at"])
    log_game_event(
        game,
        actor,
        GameEventLog.EventType.PARTICIPATION_APPROVED,
        f"{participation.explorer.username} Explorer 참가가 승인되었습니다.",
    )
    return participation


@transaction.atomic
def reject_participation(participation, actor):
    if participation.status != GameParticipation.Status.REQUESTED:
        raise ValidationError("REQUESTED 상태의 참가만 거절할 수 있습니다.")
    if participation.game.status != Game.Status.ANNOUNCED:
        raise ValidationError("ANNOUNCED 상태의 퀘스트에서만 참가를 거절할 수 있습니다.")
    participation.status = GameParticipation.Status.REJECTED
    participation.rejected_at = timezone.now()
    participation.save(update_fields=["status", "rejected_at", "updated_at"])
    log_game_event(
        participation.game,
        actor,
        GameEventLog.EventType.PARTICIPATION_REJECTED,
        f"{participation.explorer.username} Explorer 참가가 거절되었습니다.",
    )
    return participation


@transaction.atomic
def publish_hint(hint, actor):
    if hint.status != Hint.Status.DRAFT:
        raise ValidationError("DRAFT 상태의 힌트만 공개할 수 있습니다.")
    hint.status = Hint.Status.PUBLISHED
    hint.published_at = timezone.now()
    hint.save(update_fields=["status", "published_at", "updated_at"])
    if hint.is_first_hint:
        log_game_event(hint.game, actor, GameEventLog.EventType.FIRST_HINT_PUBLISHED, "첫 번째 힌트가 공개되었습니다.")
    return hint


@transaction.atomic
def respond_hint_request(hint_request, response_hint, actor):
    if hint_request.status != HintRequest.Status.REQUESTED:
        raise ValidationError("REQUESTED 상태의 힌트 요청만 응답할 수 있습니다.")
    response_hint.target_participation = hint_request.participation
    response_hint.status = Hint.Status.PUBLISHED
    response_hint.published_at = timezone.now()
    response_hint.save()
    hint_request.response_hint = response_hint
    hint_request.responded_by = actor
    hint_request.responded_at = timezone.now()
    hint_request.status = HintRequest.Status.RESPONDED
    hint_request.save(update_fields=["response_hint", "responded_by", "responded_at", "status", "updated_at"])
    log_game_event(
        hint_request.game,
        actor,
        GameEventLog.EventType.HINT_RESPONDED,
        f"{hint_request.participation.explorer.username} Explorer에게 추가 힌트가 제공되었습니다.",
    )
    return hint_request


@transaction.atomic
def request_hint(game, participation, request_message):
    if participation.status != GameParticipation.Status.APPROVED:
        raise ValidationError("참가 확정된 Explorer만 추가 힌트를 요청할 수 있습니다.")
    hint_request = HintRequest.objects.create(
        game=game,
        participation=participation,
        request_message=request_message,
    )
    log_game_event(
        game,
        participation.explorer,
        GameEventLog.EventType.HINT_REQUESTED,
        f"{participation.explorer.username} Explorer가 추가 힌트를 요청했습니다.",
    )
    return hint_request


@transaction.atomic
def submit_treasure_claim(game, participation, claim_message, claim_image):
    if game.status == Game.Status.COMPLETED:
        raise ValidationError("이미 종료된 퀘스트입니다.")
    if game.status == Game.Status.CANCELLED:
        raise ValidationError("취소된 퀘스트입니다.")
    if participation.status != GameParticipation.Status.APPROVED:
        raise ValidationError("참가 확정된 Explorer만 발견 신고를 제출할 수 있습니다.")
    claim = TreasureClaim.objects.create(
        game=game,
        participation=participation,
        claim_message=claim_message,
        claim_image=claim_image,
    )
    log_game_event(
        game,
        participation.explorer,
        GameEventLog.EventType.TREASURE_CLAIM_SUBMITTED,
        f"{participation.explorer.username} Explorer가 발견 신고를 제출했습니다.",
    )
    return claim


def _new_certificate_code():
    return f"TH-{timezone.now():%Y%m%d}-{secrets.token_urlsafe(8).replace('-', '').replace('_', '').upper()[:10]}"


def issue_treasure_certificate(claim, actor):
    issued_at = timezone.now()
    expires_at = issued_at + timezone.timedelta(days=claim.game.treasure.expires_days)
    for _ in range(5):
        try:
            certificate = TreasureCertificate.objects.create(
                game=claim.game,
                treasure=claim.game.treasure,
                claim=claim,
                owner=claim.participation.explorer,
                certificate_code=_new_certificate_code(),
                issued_at=issued_at,
                expires_at=expires_at,
            )
            log_game_event(
                claim.game,
                actor,
                GameEventLog.EventType.TREASURE_CERTIFICATE_ISSUED,
                "Treasure Certificate가 발급되었습니다.",
                {"certificate_id": certificate.id},
            )
            return certificate
        except IntegrityError:
            continue
    raise ValidationError("인증서 코드를 생성하지 못했습니다.")


@transaction.atomic
def approve_treasure_claim(claim, actor):
    if claim.status != TreasureClaim.Status.SUBMITTED:
        raise ValidationError("SUBMITTED 상태의 발견 신고만 승인할 수 있습니다.")
    if TreasureCertificate.objects.filter(game=claim.game).exists():
        raise ValidationError("한 퀘스트에는 최종 발견자를 1명만 인정할 수 있습니다.")
    claim.status = TreasureClaim.Status.APPROVED
    claim.reviewed_by = actor
    claim.reviewed_at = timezone.now()
    claim.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_at"])
    log_game_event(
        claim.game,
        actor,
        GameEventLog.EventType.TREASURE_CLAIM_APPROVED,
        f"{claim.participation.explorer.username} Explorer의 발견 신고가 승인되었습니다.",
    )
    certificate = issue_treasure_certificate(claim, actor)
    complete_game(claim.game, actor, reason="발견 신고 승인")
    return certificate


@transaction.atomic
def reject_treasure_claim(claim, actor):
    if claim.status != TreasureClaim.Status.SUBMITTED:
        raise ValidationError("SUBMITTED 상태의 발견 신고만 거절할 수 있습니다.")
    claim.status = TreasureClaim.Status.REJECTED
    claim.reviewed_by = actor
    claim.reviewed_at = timezone.now()
    claim.save(update_fields=["status", "reviewed_by", "reviewed_at", "updated_at"])
    return claim


@transaction.atomic
def redeem_certificate(certificate, actor):
    if certificate.status != TreasureCertificate.Status.ISSUED:
        raise ValidationError("ISSUED 상태의 인증서만 사용 완료 처리할 수 있습니다.")
    certificate.status = TreasureCertificate.Status.REDEEMED
    certificate.redeemed_by = actor
    certificate.redeemed_at = timezone.now()
    certificate.save(update_fields=["status", "redeemed_by", "redeemed_at", "updated_at"])
    log_game_event(
        certificate.game,
        actor,
        GameEventLog.EventType.TREASURE_CERTIFICATE_REDEEMED,
        "Treasure Certificate가 사용 완료 처리되었습니다.",
    )
    return certificate


@transaction.atomic
def complete_game(game, actor, reason=None):
    if game.status == Game.Status.CANCELLED:
        raise ValidationError("취소된 퀘스트는 종료할 수 없습니다.")
    if game.status != Game.Status.COMPLETED:
        game.status = Game.Status.COMPLETED
        game.completed_at = timezone.now()
        game.save(update_fields=["status", "completed_at", "updated_at"])
        message = "퀘스트가 종료되었습니다."
        if reason:
            message = f"{message} ({reason})"
        log_game_event(game, actor, GameEventLog.EventType.GAME_COMPLETED, message)
    return game


@transaction.atomic
def cancel_game(game, actor, reason=None):
    if game.status not in [Game.Status.DRAFT, Game.Status.ANNOUNCED, Game.Status.IN_PROGRESS]:
        raise ValidationError("현재 상태에서는 퀘스트를 취소할 수 없습니다.")
    game.status = Game.Status.CANCELLED
    game.completed_at = timezone.now()
    game.save(update_fields=["status", "completed_at", "updated_at"])
    message = "퀘스트가 취소되었습니다."
    if reason:
        message = f"{message} ({reason})"
    log_game_event(game, actor, GameEventLog.EventType.GAME_CANCELLED, message)
    return game

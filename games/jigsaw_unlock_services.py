from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Game, GameEventLog, GameParticipation, Hint, JigsawPieceUnlock
from .services import log_game_event


def get_game_jigsaw_template(game):
    hint = (
        Hint.objects.filter(
            game=game,
            is_first_hint=True,
            status__in=[Hint.Status.PUBLISHED, Hint.Status.DRAFT],
            jigsaw_template__isnull=False,
        )
        .select_related("jigsaw_template")
        .order_by("created_at", "id")
        .first()
    )
    return hint.jigsaw_template if hint else None


def _first_hint_for_game(game):
    return (
        Hint.objects.filter(
            game=game,
            is_first_hint=True,
            status__in=[Hint.Status.PUBLISHED, Hint.Status.DRAFT],
        )
        .order_by("created_at", "id")
        .first()
    )


@transaction.atomic
def unlock_piece_for_participation(
    game,
    participation,
    piece,
    actor,
    reason,
    source_hint=None,
    source_hint_request=None,
):
    template = get_game_jigsaw_template(game)
    if template is None:
        raise ValidationError("이 퀘스트에는 직소퍼즐 템플릿이 없습니다.")
    if participation.game_id != game.id:
        raise ValidationError("참가 정보가 퀘스트에 속하지 않습니다.")
    if participation.status != GameParticipation.Status.APPROVED:
        raise ValidationError("승인된 참가자에게만 퍼즐 조각을 공개할 수 있습니다.")
    if piece.template_id != template.id:
        raise ValidationError("선택한 조각이 퀘스트의 직소퍼즐 템플릿에 속하지 않습니다.")

    unlock, _ = JigsawPieceUnlock.objects.get_or_create(
        game=game,
        participation=participation,
        piece=piece,
        defaults={
            "template": template,
            "unlocked_by": actor if getattr(actor, "is_authenticated", False) else None,
            "unlock_reason": reason,
            "source_hint": source_hint,
            "source_hint_request": source_hint_request,
        },
    )
    return unlock


@transaction.atomic
def unlock_first_jigsaw_piece_for_game(game, actor):
    return []


def get_jigsaw_board_for_participation(game, participation, request=None):
    template = get_game_jigsaw_template(game)
    if template is None:
        return {
            "game_id": game.id,
            "template_id": None,
            "grid_size": None,
            "total_pieces": 0,
            "unlocked_count": 0,
            "pieces": [],
        }

    unlocked_piece_ids = set(
        JigsawPieceUnlock.objects.filter(game=game, participation=participation, template=template).values_list(
            "piece_id", flat=True
        )
    )
    pieces = []
    for piece in template.pieces.order_by("row", "col", "piece_index"):
        is_unlocked = piece.id in unlocked_piece_ids
        image_url = None
        if is_unlocked and piece.image:
            image_url = piece.image.url
            if request is not None:
                image_url = request.build_absolute_uri(image_url)
        pieces.append(
            {
                "piece_id": piece.id,
                "row": piece.row,
                "col": piece.col,
                "piece_index": piece.piece_index,
                "is_unlocked": is_unlocked,
                "image_url": image_url,
            }
        )

    return {
        "game_id": game.id,
        "template_id": template.id,
        "grid_size": template.grid_size,
        "total_pieces": len(pieces),
        "unlocked_count": len(unlocked_piece_ids),
        "pieces": pieces,
    }


@transaction.atomic
def start_game(game, actor):
    if game.status != Game.Status.ANNOUNCED:
        raise ValidationError("ANNOUNCED 상태의 퀘스트만 시작할 수 있습니다.")
    if game.participations.filter(status=GameParticipation.Status.APPROVED).count() < 1:
        raise ValidationError("승인된 참가자가 1명 이상 필요합니다.")

    first_hint = _first_hint_for_game(game)
    if first_hint is None:
        raise ValidationError("첫 번째 힌트가 필요합니다.")
    if first_hint.status == Hint.Status.DRAFT:
        first_hint.status = Hint.Status.PUBLISHED
        first_hint.published_at = timezone.now()
        first_hint.save(update_fields=["status", "published_at", "updated_at"])
        log_game_event(game, actor, GameEventLog.EventType.FIRST_HINT_PUBLISHED, "첫 번째 힌트가 공개되었습니다.")

    game.status = Game.Status.IN_PROGRESS
    game.started_at = game.started_at or timezone.now()
    game.save(update_fields=["status", "started_at", "updated_at"])

    log_game_event(game, actor, GameEventLog.EventType.GAME_STARTED, "퀘스트가 시작되었습니다.")
    return game

from io import BytesIO

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from PIL import Image

from .models import Game, Hint, JigsawHintPiece, JigsawHintTemplate


def _ensure_owner(template, actor):
    if template.created_by_id != actor.id:
        raise PermissionDenied


def _image_content(image, image_format="PNG"):
    buffer = BytesIO()
    image.save(buffer, format=image_format)
    return ContentFile(buffer.getvalue())


def generate_jigsaw_pieces(template):
    if not template.original_image:
        raise ValidationError("원본 이미지가 필요합니다.")
    if template.pieces.exists():
        raise ValidationError("이미 조각이 생성된 보물지도입니다. 다시 생성하려면 삭제 후 새로 업로드하세요.")

    with Image.open(template.original_image) as source:
        source = source.convert("RGB")
        width, height = source.size
        side = min(width, height)
        left = (width - side) // 2
        top = (height - side) // 2
        cropped = source.crop((left, top, left + side, top + side))

    cropped_name = f"jigsaw-template-{template.id}-cropped.png"
    cropped_content = _image_content(cropped)

    grid_size = template.grid_size
    piece_size = side // grid_size
    piece_index = 0
    pieces = []
    for row in range(grid_size):
        for col in range(grid_size):
            left = col * piece_size
            top = row * piece_size
            right = left + piece_size
            bottom = top + piece_size
            piece_image = cropped.crop((left, top, right, bottom))
            piece_name = f"jigsaw-template-{template.id}-piece-{piece_index}.png"
            pieces.append((piece_name, _image_content(piece_image), row, col, piece_index))
            piece_index += 1

    with transaction.atomic():
        template.cropped_image.save(cropped_name, cropped_content, save=False)
        for piece_name, piece_content, row, col, piece_index in pieces:
            piece = JigsawHintPiece(template=template, row=row, col=col, piece_index=piece_index)
            piece.image.save(piece_name, piece_content, save=False)
            piece.save()

        template.status = JigsawHintTemplate.Status.CONFIRMED
        template.save(update_fields=["cropped_image", "status", "updated_at"])
    return template


def can_delete_jigsaw_template(template):
    if template.hints.exists():
        return False
    if template.piece_unlocks.exists():
        return False
    if template.hints.filter(game__status__in=[Game.Status.IN_PROGRESS, Game.Status.COMPLETED]).exists():
        return False
    return True


@transaction.atomic
def delete_jigsaw_template(template):
    if not can_delete_jigsaw_template(template):
        raise ValidationError("퀘스트에 사용 중이거나 완료된 보물지도는 삭제할 수 없습니다.")
    template.delete()


@transaction.atomic
def select_jigsaw_piece(template, piece, actor):
    raise ValidationError("조각 선택 기능은 사용하지 않습니다.")


@transaction.atomic
def confirm_jigsaw_template(template, actor):
    _ensure_owner(template, actor)
    template.status = JigsawHintTemplate.Status.CONFIRMED
    template.save(update_fields=["status", "updated_at"])
    return template


def copy_jigsaw_final_image_to_hint(template, hint):
    if template.status != JigsawHintTemplate.Status.CONFIRMED:
        raise ValidationError("CONFIRMED 상태의 직소퍼즐 힌트만 사용할 수 있습니다.")
    if not hint.content_text:
        hint.content_text = "보물지도가 공개되었습니다."
    if not hint.image:
        hint.hint_type = Hint.HintType.TEXT
    elif hint.content_text:
        hint.hint_type = Hint.HintType.TEXT_IMAGE
    hint.jigsaw_template = template
    return hint

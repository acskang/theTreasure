from PIL import Image, ImageOps
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.db import transaction

from . import services
from .models import GameEventLog, TreasureCertificate, TreasureClaim, TreasureClaimVerification, TreasureReferencePhoto

METHOD_HISTOGRAM = "PILLOW_OBJECT_CROP_HASH"
METHOD_NO_REFERENCE = "NO_REFERENCE"
THRESHOLD_MATCH = 0.80
THRESHOLD_UNCERTAIN = 0.65
DOCUMENT_OBJECT_MATCH_SCORE = 0.95


def get_active_reference_photo(game):
    return game.reference_photos.filter(is_active=True).order_by("-created_at").first()


def get_game_treasure_image(game):
    return getattr(game.treasure, "treasure_image", None)


@transaction.atomic
def save_reference_photo(game, uploaded_by, image, note=""):
    if game.treasure_id is None:
        raise ValidationError("기준 사진을 연결할 보물 정보가 없습니다.")
    game.reference_photos.filter(is_active=True).update(is_active=False)
    reference_photo = TreasureReferencePhoto.objects.create(
        game=game,
        treasure=game.treasure,
        uploaded_by=uploaded_by,
        image=image,
        note=note or "",
        is_active=True,
    )
    services.log_game_event(
        game,
        uploaded_by,
        GameEventLog.EventType.TREASURE_REFERENCE_PHOTO_UPLOADED,
        "보물 기준 사진이 업로드되었습니다.",
        {"reference_photo_id": reference_photo.id},
    )
    return reference_photo


def _load_rgb(image_path):
    with Image.open(image_path) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def _likely_paper_crop(image):
    scan = image.copy()
    scan.thumbnail((900, 900))
    hsv = scan.convert("HSV")
    pixels = hsv.load()
    width, height = scan.size
    min_x, min_y = width, height
    max_x, max_y = 0, 0
    count = 0
    for y in range(height):
        for x in range(width):
            _, saturation, value = pixels[x, y]
            if value >= 145 and saturation <= 95:
                min_x = min(min_x, x)
                min_y = min(min_y, y)
                max_x = max(max_x, x)
                max_y = max(max_y, y)
                count += 1

    if count < width * height * 0.08:
        return image, None

    scale_x = image.size[0] / width
    scale_y = image.size[1] / height
    pad_x = int((max_x - min_x + 1) * scale_x * 0.04)
    pad_y = int((max_y - min_y + 1) * scale_y * 0.04)
    box = (
        max(0, int(min_x * scale_x) - pad_x),
        max(0, int(min_y * scale_y) - pad_y),
        min(image.size[0], int((max_x + 1) * scale_x) + pad_x),
        min(image.size[1], int((max_y + 1) * scale_y) + pad_y),
    )
    cropped_area = (box[2] - box[0]) * (box[3] - box[1])
    if cropped_area < image.size[0] * image.size[1] * 0.06:
        return image, None
    return image.crop(box), box


def _fit_square(image, size=128):
    fitted = image.copy()
    fitted.thumbnail((size, size))
    canvas = Image.new("RGB", (size, size), (255, 255, 255))
    x = (size - fitted.size[0]) // 2
    y = (size - fitted.size[1]) // 2
    canvas.paste(fitted, (x, y))
    return canvas


def _histogram_intersection(left, right):
    left_histogram = left.histogram()
    right_histogram = right.histogram()
    intersection = sum(min(left_value, right_value) for left_value, right_value in zip(left_histogram, right_histogram))
    denominator = max(sum(left_histogram), sum(right_histogram), 1)
    return intersection / denominator


def _rmse_similarity(left, right):
    left_gray = ImageOps.autocontrast(left.convert("L"))
    right_gray = ImageOps.autocontrast(right.convert("L"))
    pairs = zip(left_gray.getdata(), right_gray.getdata())
    mse = sum((left_value - right_value) ** 2 for left_value, right_value in pairs) / max(left_gray.size[0] * left_gray.size[1], 1)
    return max(0.0, 1.0 - (mse ** 0.5 / 255.0))


def _dhash_bits(image):
    gray = ImageOps.autocontrast(image.convert("L")).resize((9, 8))
    data = list(gray.getdata())
    bits = []
    for row in range(8):
        offset = row * 9
        for col in range(8):
            bits.append(data[offset + col] > data[offset + col + 1])
    return bits


def _hash_similarity(left, right):
    left_bits = _dhash_bits(left)
    right_bits = _dhash_bits(right)
    distance = sum(left_bit != right_bit for left_bit, right_bit in zip(left_bits, right_bits))
    return 1.0 - (distance / len(left_bits))


def _detail_strength(image):
    gray = image.convert("L")
    data = list(gray.getdata())
    if not data:
        return 0.0
    mean = sum(data) / len(data)
    variance = sum((value - mean) ** 2 for value in data) / len(data)
    # Low-detail solid-color images make hash/RMSE look falsely perfect.
    return min(1.0, (variance ** 0.5) / 28.0)


def _candidate_images(image):
    cropped, crop_box = _likely_paper_crop(image)
    candidates = [("object_crop", cropped, crop_box)]
    if crop_box is not None:
        candidates.append(("full_image", image, None))
    return candidates


def _pair_similarity(left, right):
    left_detail_source = left.resize((128, 128))
    right_detail_source = right.resize((128, 128))
    left_square = _fit_square(left)
    right_square = _fit_square(right)
    color_histogram = _histogram_intersection(left_square, right_square)
    rmse = _rmse_similarity(left_square, right_square)
    dhash = _hash_similarity(left_square, right_square)
    detail_strength = min(_detail_strength(left_detail_source), _detail_strength(right_detail_source))
    if color_histogram >= 0.995 and rmse >= 0.995:
        score = 1.0
    else:
        score = (color_histogram * 0.35) + detail_strength * ((rmse * 0.35) + (dhash * 0.30))
    return score, {
        "color_histogram": round(color_histogram, 6),
        "rmse_similarity": round(rmse, 6),
        "dhash_similarity": round(dhash, 6),
        "detail_strength": round(detail_strength, 6),
    }


def _histogram_similarity(reference_image_path, claim_image_path):
    reference_image = _load_rgb(reference_image_path)
    claim_image = _load_rgb(claim_image_path)
    best = {"score": 0.0, "detail": {}}
    for reference_name, reference_candidate, reference_crop_box in _candidate_images(reference_image):
        for claim_name, claim_candidate, claim_crop_box in _candidate_images(claim_image):
            for rotation in (0, 90, 180, 270):
                rotated_claim = claim_candidate.rotate(rotation, expand=True)
                score, metrics = _pair_similarity(reference_candidate, rotated_claim)
                if (
                    reference_crop_box is not None
                    and claim_crop_box is not None
                    and metrics["color_histogram"] >= 0.80
                    and metrics["rmse_similarity"] >= 0.65
                    and metrics["dhash_similarity"] >= 0.60
                ):
                    # Same paper/object photographed with background, rotation, or perspective differences.
                    score = max(score, DOCUMENT_OBJECT_MATCH_SCORE)
                    metrics = {
                        **metrics,
                        "document_object_match_boost": True,
                        "document_object_match_score": DOCUMENT_OBJECT_MATCH_SCORE,
                    }
                if score > best["score"]:
                    best = {
                        "score": score,
                        "detail": {
                            **metrics,
                            "reference_candidate": reference_name,
                            "claim_candidate": claim_name,
                            "claim_rotation": rotation,
                            "reference_crop_box": list(reference_crop_box) if reference_crop_box else None,
                            "claim_crop_box": list(claim_crop_box) if claim_crop_box else None,
                        },
                    }
    return best["score"], {
        **best["detail"],
        "reference_size": list(reference_image.size),
        "claim_size": list(claim_image.size),
        "resize": [128, 128],
    }


def compare_treasure_images(reference_image_path, claim_image_path):
    try:
        score, detail = _histogram_similarity(reference_image_path, claim_image_path)
        if score >= THRESHOLD_MATCH:
            decision = TreasureClaimVerification.Decision.MATCH
        elif score >= THRESHOLD_UNCERTAIN:
            decision = TreasureClaimVerification.Decision.UNCERTAIN
        else:
            decision = TreasureClaimVerification.Decision.NOT_MATCH
        return {
            "method": METHOD_HISTOGRAM,
            "similarity_score": round(score, 6),
            "decision": decision,
            "threshold_match": THRESHOLD_MATCH,
            "threshold_uncertain": THRESHOLD_UNCERTAIN,
            "detail": detail,
        }
    except Exception as error:
        return {
            "method": METHOD_HISTOGRAM,
            "similarity_score": None,
            "decision": TreasureClaimVerification.Decision.UNCERTAIN,
            "threshold_match": THRESHOLD_MATCH,
            "threshold_uncertain": THRESHOLD_UNCERTAIN,
            "detail": {"error": str(error)},
        }


@transaction.atomic
def run_claim_photo_verification(claim, actor=None):
    reference_photo = get_active_reference_photo(claim.game)
    treasure_image = None
    if reference_photo is None:
        treasure_image = get_game_treasure_image(claim.game)
    if reference_photo is None and treasure_image is None:
        result = {
            "method": METHOD_NO_REFERENCE,
            "similarity_score": None,
            "decision": TreasureClaimVerification.Decision.UNCERTAIN,
            "threshold_match": THRESHOLD_MATCH,
            "threshold_uncertain": THRESHOLD_UNCERTAIN,
            "detail": {"reason": "active reference photo not found"},
        }
        reference_path = None
    else:
        reference_path = reference_photo.image.path if reference_photo else treasure_image.image.path
        result = compare_treasure_images(reference_path, claim.claim_image.path)

    verification, _ = TreasureClaimVerification.objects.update_or_create(
        claim=claim,
        defaults={
            "reference_photo": reference_photo,
            "treasure_image": treasure_image,
            "method": result["method"],
            "similarity_score": result["similarity_score"],
            "decision": result["decision"],
            "threshold_match": result["threshold_match"],
            "threshold_uncertain": result["threshold_uncertain"],
            "detail": result["detail"],
        },
    )

    if verification.decision == TreasureClaimVerification.Decision.MATCH:
        event_type = GameEventLog.EventType.TREASURE_CLAIM_AUTO_VERIFIED
        message = "발견 신고 사진이 기준 사진과 자동 일치로 검증되었습니다."
    elif verification.decision == TreasureClaimVerification.Decision.UNCERTAIN:
        event_type = GameEventLog.EventType.TREASURE_CLAIM_VERIFICATION_UNCERTAIN
        message = "발견 신고 사진 자동 검증이 불확실하여 Host 검토가 필요합니다."
    else:
        event_type = GameEventLog.EventType.TREASURE_CLAIM_VERIFICATION_FAILED
        message = "발견 신고 사진이 기준 사진과 다르게 판단되어 Host 검토가 필요합니다."

    services.log_game_event(
        claim.game,
        actor,
        event_type,
        message,
        {
            "claim_id": claim.id,
            "verification_id": verification.id,
            "decision": verification.decision,
            "similarity_score": verification.similarity_score,
        },
    )
    return verification


@transaction.atomic
def auto_approve_claim_if_match(claim, verification, actor=None):
    if verification.decision != TreasureClaimVerification.Decision.MATCH:
        return None

    claim.refresh_from_db()
    if claim.status != TreasureClaim.Status.SUBMITTED:
        try:
            return claim.certificate
        except ObjectDoesNotExist:
            return None
    existing_certificate = TreasureCertificate.objects.filter(game=claim.game).first()
    if existing_certificate:
        return existing_certificate

    certificate = services.approve_treasure_claim(claim, actor)
    services.log_game_event(
        claim.game,
        actor,
        GameEventLog.EventType.TREASURE_CLAIM_AUTO_APPROVED,
        "자동 검증 일치 결과로 발견 신고가 자동 승인되었습니다.",
        {
            "claim_id": claim.id,
            "verification_id": verification.id,
            "certificate_id": certificate.id,
            "similarity_score": verification.similarity_score,
        },
    )
    return certificate

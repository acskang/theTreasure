# 29. Codex AI Treasure Photo Verification Prompt

## Codex 실행 프롬프트

```text
너는 현재 `theTreasure` 프로젝트에 AI 보물 사진 자동 검증 기능을 구현하는 Codex 개발자이다.

현재 작업 위치는 Django root directory인 `theTreasure/`이다.

먼저 아래 문서들을 읽고 현재 구조를 이해하라.

- ./docs/28_ai_treasure_photo_verification_design.md
- ./docs/05_database_design.md
- ./docs/06_api_design.md
- ./docs/10_security_privacy_design.md
- ./docs/23_jigsaw_unlock_board_design.md
- ./docs/25_treasure_ux_design_spec.md

이번 작업 목표:
Host가 보물을 숨기기 전에 기준 보물 사진을 업로드하고, Explorer가 발견 신고 시 보물 사진을 업로드하면 서버가 두 이미지를 자동 비교한다. 같은 보물로 판단되면 자동으로 보물찾기 성공 처리하고, TreasureCertificate를 발급하며, 게임을 종료한다.

중요 원칙:
- 기존 TreasureClaim 수동 승인 흐름을 깨뜨리지 마라.
- 자동 검증이 불확실하면 기존 Host 수동 검토로 fallback한다.
- 기준 보물 사진은 Host만 볼 수 있어야 한다.
- Explorer/Audience API로 기준 사진 URL을 노출하지 마라.
- 외부 유료 API는 사용하지 마라.
- MVP에서는 로컬 이미지 유사도 기반으로 구현한다.
- GPS, QR, WebSocket, 실제 직소퍼즐 모양은 추가하지 마라.

1. 모델 추가

새 모델 2개를 추가하라.

1) TreasureReferencePhoto

필드:
- game: FK Game
- treasure: FK Treasure
- uploaded_by: FK User
- image: ImageField upload_to="treasures/reference/"
- note: TextField blank
- is_active: BooleanField default True
- created_at
- updated_at

정책:
- game별 active 기준 사진은 1개를 사용한다.
- 새 active 사진 업로드 시 기존 active를 False로 바꾸는 방식 권장.

2) TreasureClaimVerification

필드:
- claim: OneToOneField TreasureClaim
- reference_photo: FK TreasureReferencePhoto, null/blank 가능
- method: CharField
- similarity_score: FloatField null/blank
- decision: MATCH, NOT_MATCH, UNCERTAIN
- threshold_match: FloatField
- threshold_uncertain: FloatField
- detail: JSONField default dict
- created_at
- updated_at

2. EventType 추가

GameEventLog.EventType에 다음을 추가하라.

- TREASURE_REFERENCE_PHOTO_UPLOADED
- TREASURE_CLAIM_AUTO_VERIFIED
- TREASURE_CLAIM_AUTO_APPROVED
- TREASURE_CLAIM_VERIFICATION_UNCERTAIN
- TREASURE_CLAIM_VERIFICATION_FAILED

3. 이미지 비교 서비스 구현

새 파일을 만들 수 있으면 만든다.

- games/treasure_verification_services.py

필수 함수:
- get_active_reference_photo(game)
- compare_treasure_images(reference_image_path, claim_image_path)
- run_claim_photo_verification(claim, actor=None)
- auto_approve_claim_if_match(claim, verification, actor=None)

compare_treasure_images 요구사항:
- 외부 유료 API 사용 금지
- 로컬 이미지 비교 사용
- 가능한 구현 순서:
  1. Pillow 기반 resize + histogram similarity
  2. imagehash가 설치되어 있으면 perceptual hash 활용
  3. opencv가 이미 있거나 쉽게 추가 가능하면 ORB feature matching 추가
- 과도한 dependency를 추가하지 마라.
- 결과는 0.0~1.0 similarity_score로 정규화한다.

초기 threshold:
- threshold_match = 0.82
- threshold_uncertain = 0.65

판정:
- score >= 0.82 → MATCH
- 0.65 <= score < 0.82 → UNCERTAIN
- score < 0.65 → NOT_MATCH

주의:
- NOT_MATCH여도 자동 거절하지 말고 수동 검토 가능 상태를 유지한다.
- MATCH일 때만 자동 승인한다.

4. 자동 검증 흐름 연결

기존 POST /api/games/{game_id}/claims/ 로직에서 claim 생성 후 자동 검증을 실행하라.

흐름:
- TreasureClaim SUBMITTED 생성
- run_claim_photo_verification 실행
- verification.decision == MATCH이면 auto_approve_claim_if_match 실행
- 기존 approve_treasure_claim 서비스 흐름을 재사용한다.
- TreasureClaim APPROVED
- TreasureCertificate ISSUED
- Game COMPLETED
- EventLog 기록

UNCERTAIN 또는 NOT_MATCH:
- TreasureClaim은 SUBMITTED 유지
- Host 수동 검토 가능
- Verification 결과만 저장
- EventLog 기록

5. Host Web 변경

게임 생성 또는 게임 상세/관리 화면에 기준 보물 사진 업로드 기능을 추가하라.

추천:
- 게임 생성 화면에 기준 사진 optional 필드 추가
- 게임 상세/관리 화면에 "보물 기준 사진" 섹션 추가
- 기준 사진 업로드/교체 화면 또는 action 추가

표시:
- 기준 사진 썸네일
- 업로드 시각
- 메모
- active 여부
- "Host만 볼 수 있습니다" 안내

권한:
- 해당 게임 Host만 기준 사진 조회/업로드/교체 가능
- 다른 Host 접근 불가

6. 발견 신고 화면/상세 변경

Host 웹에서 TreasureClaim 목록/상세에 자동 검증 결과를 표시하라.

표시:
- decision: MATCH / UNCERTAIN / NOT_MATCH
- similarity_score
- method
- reference thumbnail
- claim thumbnail
- 자동 승인 여부
- Host 수동 승인/거절 버튼은 기존처럼 유지

7. API 응답 변경

POST /api/games/{game_id}/claims/ 응답에 verification 정보를 추가하라.

예:
{
  "id": 1,
  "status": "APPROVED",
  "claim_message": "...",
  "claim_image_url": "...",
  "verification": {
    "decision": "MATCH",
    "similarity_score": 0.88,
    "message": "보물찾기 성공입니다."
  },
  "certificate": {
    "id": 3,
    "certificate_code": "TH-..."
  }
}

UNCERTAIN:
{
  "verification": {
    "decision": "UNCERTAIN",
    "similarity_score": 0.72,
    "message": "Host가 확인 중입니다."
  }
}

NOT_MATCH:
{
  "verification": {
    "decision": "NOT_MATCH",
    "similarity_score": 0.44,
    "message": "자동 확인이 어렵습니다. Host 검토가 필요합니다."
  }
}

기준 사진 URL은 절대 Explorer API 응답에 포함하지 마라.

8. Android 변경

TreasureClaimScreen에 설명 문구를 추가하라.

문구:
"보물을 찾았다면 보물이 잘 보이도록 사진을 촬영해 업로드하세요. Host가 등록한 기준 사진과 자동 비교됩니다."

claim 제출 후 verification 응답 처리:
- MATCH: "보물찾기 성공입니다"
- UNCERTAIN: "Host가 확인 중입니다"
- NOT_MATCH: "자동 확인이 어렵습니다. Host 검토가 필요합니다"

certificate가 응답에 있으면 인증서 확인으로 이동할 수 있게 하거나 성공 화면에서 안내한다.

9. 테스트

Backend 테스트:
- Host 기준 사진 업로드 테스트
- 기준 사진은 Host만 조회 가능
- Explorer claim_image 업로드 시 자동 검증 실행
- 기준 사진이 없으면 UNCERTAIN
- 동일 이미지면 MATCH
- 전혀 다른 이미지면 NOT_MATCH 또는 UNCERTAIN
- MATCH 시 TreasureClaim APPROVED
- MATCH 시 TreasureCertificate ISSUED
- MATCH 시 Game COMPLETED
- API 응답에 verification 결과 포함
- 기준 사진 URL이 Explorer API에 노출되지 않음

Android:
- assembleDebug 통과
- claim 응답 verification 파싱 컴파일 통과
- 성공/검토중 메시지 UI 컴파일 통과

10. 검증 명령

Backend:
python3 manage.py check
python3 manage.py makemigrations
python3 manage.py migrate
python3 manage.py test
python3 manage.py spectacular --file schema.yml
python3 manage.py makemigrations --check --dry-run

Android:
cd mobile
./gradlew assembleDebug

11. 최종 보고 형식

[AI 보물 사진 자동 검증 기능 구현 결과]

1. 구현 요약
- 내용:

2. 모델/마이그레이션
- TreasureReferencePhoto:
- TreasureClaimVerification:
- migration:

3. 이미지 비교 방식
- method:
- threshold:
- decision:

4. Host Web 변경
- 기준 사진 업로드:
- 기준 사진 조회 권한:
- claim 검증 결과 표시:

5. API 변경
- claims 응답 verification:
- 기준 사진 비노출:

6. Android 변경
- Claim 화면:
- verification 메시지:

7. 자동 승인 흐름
- MATCH:
- UNCERTAIN:
- NOT_MATCH:

8. 테스트/검증
- check:
- migrate:
- test:
- spectacular:
- makemigrations --check:
- assembleDebug:

9. 변경 파일
- 파일 목록:

10. 남은 리스크
- 항목:
```

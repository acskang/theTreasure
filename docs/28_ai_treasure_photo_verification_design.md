# 28. AI Treasure Photo Verification Design

> Project: 보물찾기 Treasure Hunt Service  
> Feature: AI 보물 사진 자동 검증  
> Backend: Django + DRF  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Existing flow: TreasureClaim + Host manual approval  

## 1. 기능 개요

Host가 보물을 숨기기 전에 실제 보물 사진을 촬영해 서버에 보관하고, Explorer가 보물을 찾은 뒤 앱에서 보물 사진을 업로드하면, 서버가 두 이미지를 비교하여 같은 보물인지 자동으로 판단하는 기능이다.

기존 흐름:

```text
Explorer 발견 신고
→ claim_message + claim_image 업로드
→ Host 수동 검토
→ Host 승인
→ TreasureCertificate 발급
→ Game 종료
```

확장 흐름:

```text
Host 기준 보물 사진 업로드
→ 기준 사진은 Host만 조회 가능
→ Explorer 발견 사진 업로드
→ 서버가 기준 사진과 발견 사진 자동 비교
→ 같은 보물로 판단되면 자동 성공 처리
→ "보물찾기 성공입니다" 메시지 표시
→ TreasureCertificate 발급
→ Game 종료
```

## 2. 사용자 시나리오

### 2.1 Host 기준 사진 등록

1. Host가 게임 생성 또는 게임 상세 관리 화면으로 이동한다.
2. 보물을 숨기기 전에 보물 사진을 촬영한다.
3. Django 웹에서 보물 기준 사진을 업로드한다.
4. 기준 사진은 서버에 저장되지만 Explorer/Audience에게 노출되지 않는다.
5. Host만 해당 기준 사진을 볼 수 있다.

### 2.2 Explorer 발견 사진 업로드

1. Explorer가 실제 보물을 찾는다.
2. Android 앱에서 보물 발견 신고 화면으로 이동한다.
3. 보물이 잘 보이도록 사진을 촬영하거나 선택해 업로드한다.
4. 서버가 Host 기준 사진과 Explorer 업로드 사진을 비교한다.
5. MATCH이면 자동으로 보물찾기 성공 처리한다.
6. UNCERTAIN이면 Host 수동 검토로 fallback한다.
7. NOT_MATCH도 자동 거절하지 않고 Host 검토가 가능하도록 한다.

## 3. 권한 정책

| 대상 | 기준 사진 조회 |
|---|---:|
| 해당 게임 Host | 가능 |
| 다른 Host | 불가 |
| Explorer | 불가 |
| Audience | 불가 |
| 비로그인 사용자 | 불가 |
| Superuser/Admin | 가능 |

중요:

```text
Host 기준 보물 사진은 Android API로 노출하지 않는다.
Explorer는 자신의 발견 신고 사진만 볼 수 있다.
Audience는 기준 사진과 발견 사진을 볼 수 없다.
```

## 4. 이미지 저장 정책

새 저장 위치:

```text
media/treasures/reference/
media/claims/
```

| 이미지 | 저장 위치 | 공개 정책 |
|---|---|---|
| Host 기준 보물 사진 | media/treasures/reference/ | Host 전용 |
| Explorer 발견 사진 | media/claims/ | Explorer 본인 + Host |
| 검증용 debug 이미지 | MVP 제외 | 저장하지 않음 |

## 5. 데이터 모델

새 모델 2개를 추가한다.

```text
TreasureReferencePhoto
TreasureClaimVerification
```

## 6. TreasureReferencePhoto 모델

| 필드 | 타입 | 설명 |
|---|---|---|
| game | FK Game | 기준 사진이 속한 게임 |
| treasure | FK Treasure | 기준 사진이 속한 보물 |
| uploaded_by | FK User | 업로드한 Host |
| image | ImageField | 기준 보물 사진 |
| note | TextField blank | Host 메모 |
| is_active | BooleanField | 현재 검증 기준으로 사용할지 여부 |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

정책:

```text
게임별 active 기준 사진은 최신 1개를 사용한다.
새 active 사진 업로드 시 기존 active 사진은 is_active=False 처리한다.
```

## 7. TreasureClaimVerification 모델

| 필드 | 타입 | 설명 |
|---|---|---|
| claim | OneToOneField TreasureClaim | 검증 대상 발견 신고 |
| reference_photo | FK TreasureReferencePhoto null/blank | 비교 기준 사진 |
| method | CharField | HISTOGRAM, PHASH, ORB, CLIP, VISION_LLM 등 |
| similarity_score | FloatField null/blank | 0.0~1.0 유사도 점수 |
| decision | CharField | MATCH, NOT_MATCH, UNCERTAIN |
| threshold_match | FloatField | MATCH 기준값 |
| threshold_uncertain | FloatField | UNCERTAIN 기준값 |
| detail | JSONField | 비교 세부 결과 |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

decision:

| 값 | 의미 |
|---|---|
| MATCH | 같은 보물로 판단 |
| NOT_MATCH | 다른 물체로 판단 |
| UNCERTAIN | 자동 판단 불확실, Host 수동 검토 필요 |

## 8. 이미지 비교 방식

MVP에서는 외부 유료 API 없이 로컬 이미지 비교로 시작한다.

권장 순서:

```text
1. Pillow 기반 resize + histogram similarity
2. imagehash가 설치되어 있으면 pHash 추가
3. opencv가 이미 있거나 쉽게 추가 가능하면 ORB feature matching 추가
4. 나중에 CLIP/Vision LLM 확장
```

초기 threshold:

```text
similarity_score >= 0.82 → MATCH
0.65 <= similarity_score < 0.82 → UNCERTAIN
similarity_score < 0.65 → NOT_MATCH
```

주의:

```text
NOT_MATCH도 자동 거절하지 않는다.
MATCH일 때만 자동 승인한다.
UNCERTAIN/NOT_MATCH는 Host 수동 검토가 가능해야 한다.
```

## 9. 자동 승인 정책

MATCH일 때 기존 `approve_treasure_claim` 서비스 흐름을 재사용한다.

처리:

```text
TreasureClaim APPROVED
TreasureCertificate ISSUED
Game COMPLETED
GameEventLog 기록
Explorer에게 "보물찾기 성공입니다" 표시
Host에게 이벤트 로그 표시
```

## 10. GameEventLog 확장

추가 이벤트 타입:

```text
TREASURE_REFERENCE_PHOTO_UPLOADED
TREASURE_CLAIM_AUTO_VERIFIED
TREASURE_CLAIM_AUTO_APPROVED
TREASURE_CLAIM_VERIFICATION_UNCERTAIN
TREASURE_CLAIM_VERIFICATION_FAILED
```

## 11. Host Web 변경

### 11.1 게임 생성/상세

게임 생성 또는 게임 상세/관리 화면에 기준 보물 사진 업로드 필드를 추가한다.

문구:

```text
보물 기준 사진 업로드
보물을 숨기기 전에 촬영한 기준 사진입니다. Explorer/Audience에게 공개되지 않습니다.
```

### 11.2 게임 상세/관리

`보물 기준 사진` 섹션 추가:

- 기준 사진 썸네일
- 업로드 시각
- 메모
- 교체 업로드 버튼
- Host만 볼 수 있다는 안내

### 11.3 발견 신고 상세/목록

자동 검증 결과 표시:

```text
decision
similarity_score
method
기준 사진 썸네일
Explorer 제출 사진
자동 승인 여부
```

## 12. Android 변경

TreasureClaimScreen 설명 문구:

```text
보물을 찾았다면 보물이 잘 보이도록 사진을 촬영해 업로드하세요.
Host가 등록한 기준 사진과 자동 비교됩니다.
```

제출 후 메시지:

| 결과 | 메시지 |
|---|---|
| MATCH | 보물찾기 성공입니다 |
| UNCERTAIN | Host가 확인 중입니다 |
| NOT_MATCH | 자동 확인이 어렵습니다. Host 검토가 필요합니다 |

## 13. API 변경

기존 API:

```text
POST /api/games/{game_id}/claims/
```

이 API에서 claim_image 업로드 후 자동 검증을 실행한다.

응답에 verification 정보를 추가한다.

예:

```json
{
  "id": 1,
  "status": "APPROVED",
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
```

기준 사진 URL은 절대 Explorer API 응답에 포함하지 않는다.

## 14. 서비스 함수

추천 파일:

```text
games/treasure_verification_services.py
```

함수:

```python
get_active_reference_photo(game)
compare_treasure_images(reference_image_path, claim_image_path)
run_claim_photo_verification(claim, actor=None)
auto_approve_claim_if_match(claim, verification, actor=None)
```

## 15. 테스트

Backend:

1. Host 기준 사진 업로드 테스트
2. 기준 사진은 Host만 조회 가능
3. Explorer claim_image 업로드 시 자동 검증 실행
4. 기준 사진이 없으면 UNCERTAIN
5. 동일 이미지면 MATCH
6. 전혀 다른 이미지면 NOT_MATCH 또는 UNCERTAIN
7. MATCH 시 TreasureClaim APPROVED
8. MATCH 시 TreasureCertificate ISSUED
9. MATCH 시 Game COMPLETED
10. API 응답에 verification 결과 포함
11. 기준 사진 URL이 Explorer API에 노출되지 않음

Android:

1. TreasureClaimScreen 설명 문구 표시
2. MATCH 응답이면 성공 메시지 표시
3. UNCERTAIN이면 Host 확인 중 표시
4. 기존 claim image upload 흐름 유지

## 16. 완료 기준

1. Host가 기준 보물 사진 업로드 가능
2. 기준 사진은 Host만 조회 가능
3. Explorer가 발견 사진 업로드 가능
4. 서버가 기준 사진과 발견 사진을 자동 비교
5. 비교 결과가 DB에 저장됨
6. MATCH이면 자동 승인/인증서 발급/게임 종료
7. UNCERTAIN이면 Host 수동 검토 유지
8. Explorer API 응답에 검증 결과 메시지 포함
9. Android에서 성공/검토중 메시지 표시
10. 기존 Host 수동 승인 흐름이 깨지지 않음
11. `python3 manage.py check`, `python3 manage.py test`, `./gradlew assembleDebug` 통과

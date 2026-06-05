# 05. Database Design

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. 모델 목록

MVP 1차 모델은 아래 8개이다.

| 모델 | 설명 |
|---|---|
| Game | 보물찾기 게임 |
| Treasure | 게임에 연결된 보물/교환권 정보 |
| TreasureCertificate | 보물 발견 후 Explorer에게 발급되는 인증서 |
| GameParticipation | Explorer의 게임 참가 정보 |
| Hint | 공통 힌트 또는 개인 힌트 |
| HintRequest | Explorer의 추가 힌트 요청 |
| TreasureClaim | Explorer의 발견 신고 |
| GameEventLog | 게임 주요 이벤트 로그 |

## 2. Treasure

| 필드 | 타입 | 설명 |
|---|---|---|
| title | CharField | 보물 이름 |
| description | TextField | 보물 설명 |
| reward_type | CharField choices | VOUCHER, PRODUCT, COUPON, ETC |
| estimated_value | PositiveIntegerField null/blank | 예상 가치 |
| usage_note | TextField blank | 사용/교환 방법 |
| expires_days | PositiveIntegerField | 인증서 발급 후 만료 일수 |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

## 3. Game

| 필드 | 타입 | 설명 |
|---|---|---|
| host | FK User | Host |
| treasure | OneToOneField/FK Treasure | 연결 보물 |
| title | CharField | 게임 제목 |
| description | TextField | 게임 설명 |
| status | CharField choices | DRAFT, ANNOUNCED, IN_PROGRESS, COMPLETED, CANCELLED |
| participation_type | CharField choices | APPROVAL, FIRST_COME |
| max_explorers | PositiveIntegerField | 참가 정원 |
| audience_enabled | BooleanField | Audience 허용 여부 |
| started_at | DateTimeField null/blank | 시작 시각 |
| announced_at | DateTimeField null/blank | 공표 시각 |
| completed_at | DateTimeField null/blank | 종료 시각 |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

## 4. GameParticipation

| 필드 | 타입 | 설명 |
|---|---|---|
| game | FK Game | 게임 |
| explorer | FK User | Explorer |
| status | CharField choices | REQUESTED, APPROVED, REJECTED, CANCELLED |
| requested_at | DateTimeField | 신청 시각 |
| approved_at | DateTimeField null/blank | 승인 시각 |
| rejected_at | DateTimeField null/blank | 거절 시각 |
| cancelled_at | DateTimeField null/blank | 취소 시각 |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

제약:

```text
unique(game, explorer)
```

## 5. Hint

| 필드 | 타입 | 설명 |
|---|---|---|
| game | FK Game | 게임 |
| created_by | FK User | 작성 Host |
| target_participation | FK GameParticipation null/blank | 개인 힌트 대상 |
| title | CharField | 힌트 제목 |
| content_text | TextField blank | 힌트 텍스트 |
| image | ImageField upload_to=hints/ null/blank | 힌트 이미지 |
| hint_type | CharField choices | TEXT, IMAGE, TEXT_IMAGE |
| status | CharField choices | DRAFT, PUBLISHED, ARCHIVED |
| is_first_hint | BooleanField | 첫 번째 힌트 여부 |
| published_at | DateTimeField null/blank | 공개 시각 |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

정책:

- `target_participation`이 비어 있으면 공통 힌트
- `target_participation`이 있으면 개인 힌트
- 첫 번째 힌트는 `is_first_hint=True`
- Explorer에게는 PUBLISHED 상태 힌트만 노출

## 6. HintRequest

| 필드 | 타입 | 설명 |
|---|---|---|
| game | FK Game | 게임 |
| participation | FK GameParticipation | 요청 Explorer 참가 정보 |
| request_message | TextField | 요청 메시지 |
| status | CharField choices | REQUESTED, RESPONDED, REJECTED, CANCELLED |
| response_hint | FK Hint null/blank | Host가 제공한 개인 힌트 |
| responded_by | FK User null/blank | 응답 Host |
| requested_at | DateTimeField | 요청 시각 |
| responded_at | DateTimeField null/blank | 응답 시각 |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

## 7. TreasureClaim

| 필드 | 타입 | 설명 |
|---|---|---|
| game | FK Game | 게임 |
| participation | FK GameParticipation | 발견 신고 Explorer 참가 정보 |
| claim_message | TextField | 발견 신고 메시지 |
| claim_image | ImageField upload_to=claims/ | 인증 사진 |
| status | CharField choices | SUBMITTED, APPROVED, REJECTED, CANCELLED |
| reviewed_by | FK User null/blank | 검토 Host |
| reviewed_at | DateTimeField null/blank | 검토 시각 |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

## 8. TreasureCertificate

| 필드 | 타입 | 설명 |
|---|---|---|
| game | FK Game | 게임 |
| treasure | FK Treasure | 보물 |
| claim | OneToOneField TreasureClaim | 승인된 발견 신고 |
| owner | FK User | 소유 Explorer |
| certificate_code | CharField unique | 고유 인증 코드 |
| status | CharField choices | ISSUED, REDEEMED, EXPIRED, CANCELLED |
| issued_at | DateTimeField | 발급 시각 |
| expires_at | DateTimeField | 만료 시각 |
| redeemed_at | DateTimeField null/blank | 사용 완료 시각 |
| redeemed_by | FK User null/blank | 사용 완료 처리 Host |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

## 9. GameEventLog

| 필드 | 타입 | 설명 |
|---|---|---|
| game | FK Game | 게임 |
| actor | FK User null/blank | 행위자 |
| event_type | CharField choices | 이벤트 유형 |
| message | CharField/TextField | 표시 메시지 |
| metadata | JSONField default=dict | 추가 데이터 |
| created_at | DateTimeField | 이벤트 발생 시각 |

이벤트 유형:

```text
GAME_ANNOUNCED
PARTICIPATION_REQUESTED
PARTICIPATION_APPROVED
PARTICIPATION_REJECTED
FIRST_HINT_PUBLISHED
HINT_REQUESTED
HINT_RESPONDED
TREASURE_CLAIM_SUBMITTED
TREASURE_CLAIM_APPROVED
TREASURE_CERTIFICATE_ISSUED
TREASURE_CERTIFICATE_REDEEMED
GAME_COMPLETED
GAME_CANCELLED
```

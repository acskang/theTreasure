# 13. Codex Backend Step 02 - Models & Migrations

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

`games` 앱에 MVP 1차 모델 8개를 구현하고 마이그레이션한다.

## Codex 실행 프롬프트

```text
너는 Django 모델 설계와 구현을 담당한다.

전제:
- Django root directory: theTreasure
- Django app: games
- DB: sqlite3
- 기존 기능을 절대 깨뜨리지 않는다.

이번 단계에서 구현할 모델:
1. Treasure
2. Game
3. GameParticipation
4. Hint
5. HintRequest
6. TreasureClaim
7. TreasureCertificate
8. GameEventLog

상태값:
Game:
- DRAFT
- ANNOUNCED
- IN_PROGRESS
- COMPLETED
- CANCELLED

GameParticipation:
- REQUESTED
- APPROVED
- REJECTED
- CANCELLED

Hint:
- DRAFT
- PUBLISHED
- ARCHIVED

HintRequest:
- REQUESTED
- RESPONDED
- REJECTED
- CANCELLED

TreasureClaim:
- SUBMITTED
- APPROVED
- REJECTED
- CANCELLED

TreasureCertificate:
- ISSUED
- REDEEMED
- EXPIRED
- CANCELLED

Treasure fields:
- title
- description
- reward_type: VOUCHER, PRODUCT, COUPON, ETC
- estimated_value
- usage_note
- expires_days
- created_at
- updated_at

Game fields:
- host: FK User
- treasure: 연결 보물
- title
- description
- status
- participation_type: APPROVAL, FIRST_COME
- max_explorers
- audience_enabled
- started_at
- announced_at
- completed_at
- created_at
- updated_at

GameParticipation fields:
- game
- explorer
- status
- requested_at
- approved_at
- rejected_at
- cancelled_at
- created_at
- updated_at
- unique(game, explorer)

Hint fields:
- game
- created_by
- target_participation nullable
- title
- content_text
- image upload_to hints/
- hint_type: TEXT, IMAGE, TEXT_IMAGE
- status
- is_first_hint
- published_at
- created_at
- updated_at

HintRequest fields:
- game
- participation
- request_message
- status
- response_hint nullable
- responded_by nullable
- requested_at
- responded_at
- created_at
- updated_at

TreasureClaim fields:
- game
- participation
- claim_message
- claim_image upload_to claims/
- status
- reviewed_by nullable
- reviewed_at nullable
- created_at
- updated_at

TreasureCertificate fields:
- game
- treasure
- claim OneToOne
- owner
- certificate_code unique
- status
- issued_at
- expires_at
- redeemed_at nullable
- redeemed_by nullable
- created_at
- updated_at

GameEventLog fields:
- game
- actor nullable
- event_type
- message
- metadata JSONField default dict
- created_at

Event types:
- GAME_ANNOUNCED
- PARTICIPATION_REQUESTED
- PARTICIPATION_APPROVED
- PARTICIPATION_REJECTED
- FIRST_HINT_PUBLISHED
- HINT_REQUESTED
- HINT_RESPONDED
- TREASURE_CLAIM_SUBMITTED
- TREASURE_CLAIM_APPROVED
- TREASURE_CERTIFICATE_ISSUED
- TREASURE_CERTIFICATE_REDEEMED
- GAME_COMPLETED
- GAME_CANCELLED

추가 작업:
1. admin.py에 모든 모델을 등록하고 list_display/search/filter를 적절히 설정한다.
2. 모델 __str__을 작성한다.
3. makemigrations, migrate를 수행한다.
4. python manage.py check가 통과되게 한다.

주의:
- null/blank 정책을 실용적으로 적용한다.
- 이미지 필드는 Pillow 의존성을 고려한다.
- 기존 파일을 삭제하지 않는다.
```
```

## 완료 기준

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py check
```

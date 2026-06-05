# 17. Codex Backend Step 06 - Event Log & Status Transition

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

게임 상태 전이와 GameEventLog 기록을 서비스 함수로 일관되게 처리한다.

## Codex 실행 프롬프트

```text
너는 Django 비즈니스 로직 안정화 작업을 담당한다.

전제:
- Django root directory: theTreasure
- Django app: games
- 기존 웹/API 기능을 깨뜨리지 않는다.

이번 단계 목표:
- 상태 전이 로직을 games/services.py에 모은다.
- 주요 동작마다 GameEventLog를 기록한다.
- Host 웹과 DRF API가 가능하면 같은 service 함수를 사용하게 한다.

구현할 서비스 함수 예시:
- log_game_event(game, actor, event_type, message, metadata=None)
- announce_game(game, actor)
- join_game(game, explorer)
- approve_participation(participation, actor)
- reject_participation(participation, actor)
- publish_hint(hint, actor)
- respond_hint_request(hint_request, response_hint, actor)
- submit_treasure_claim(game, participation, claim_message, claim_image)
- approve_treasure_claim(claim, actor)
- reject_treasure_claim(claim, actor)
- issue_treasure_certificate(claim, actor)
- redeem_certificate(certificate, actor)
- complete_game(game, actor, reason=None)
- cancel_game(game, actor, reason=None)

상태 전이:
1. announce_game:
   - DRAFT -> ANNOUNCED
   - announced_at 설정
   - GAME_ANNOUNCED 로그

2. join_game:
   - 중복 참가 방지
   - FIRST_COME이면 정원 확인 후 APPROVED
   - APPROVAL이면 REQUESTED
   - PARTICIPATION_REQUESTED 또는 PARTICIPATION_APPROVED 로그
   - APPROVED 참가자가 1명 이상이면 ANNOUNCED -> IN_PROGRESS

3. approve_participation:
   - REQUESTED -> APPROVED
   - approved_at 설정
   - PARTICIPATION_APPROVED 로그
   - Game ANNOUNCED이면 IN_PROGRESS

4. publish_hint:
   - DRAFT -> PUBLISHED
   - published_at 설정
   - is_first_hint이면 FIRST_HINT_PUBLISHED 로그

5. respond_hint_request:
   - HintRequest REQUESTED -> RESPONDED
   - response_hint 연결
   - responded_by/responded_at 설정
   - HINT_RESPONDED 로그

6. submit_treasure_claim:
   - TreasureClaim SUBMITTED 생성
   - TREASURE_CLAIM_SUBMITTED 로그

7. approve_treasure_claim:
   - SUBMITTED -> APPROVED
   - reviewed_by/reviewed_at 설정
   - TreasureCertificate ISSUED 생성
   - Game COMPLETED
   - TREASURE_CLAIM_APPROVED
   - TREASURE_CERTIFICATE_ISSUED
   - GAME_COMPLETED 로그

8. redeem_certificate:
   - ISSUED -> REDEEMED
   - redeemed_by/redeemed_at 설정
   - TREASURE_CERTIFICATE_REDEEMED 로그

요구사항:
- certificate_code는 예측하기 어렵고 unique하게 생성한다.
- 이미 COMPLETED인 게임에는 추가 승인/신고가 되지 않도록 방어한다.
- transaction.atomic을 필요한 곳에 사용한다.
- python manage.py check 통과
```
```

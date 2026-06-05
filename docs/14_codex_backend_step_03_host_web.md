# 14. Codex Backend Step 03 - Host Web UI

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

Django Template + Bootstrap 5 기반 Host 웹 화면을 구현한다.

## Codex 실행 프롬프트

```text
너는 Django 웹 UI 구현을 담당한다.

전제:
- Django root directory: theTreasure
- Django app: games
- Host 웹은 Django Template + Bootstrap 5 사용
- 로그인한 사용자는 누구나 Host 기능을 사용할 수 있다.
- 단, 게임 관리는 본인이 만든 게임만 가능하다.
- 기존 기능을 깨뜨리지 않는다.

이번 단계에서 구현할 화면:
1. Host 대시보드
2. 내 게임 목록
3. 게임 생성 화면
4. 게임 상세/관리 화면
5. 게임 공표 버튼
6. 참가 신청자 목록
7. 참가 승인/거절 기능
8. 첫 번째 힌트 등록/공개 화면
9. 추가 힌트 요청 목록
10. 추가 힌트 제공 화면
11. 발견 신고 목록
12. 발견 승인/거절 기능
13. Treasure Certificate 목록
14. Treasure Certificate 사용 완료 처리
15. 게임 수동 종료 버튼
16. 이벤트 로그 화면

게임 생성 방식:
- 한 화면에서 Game 정보와 Treasure 정보를 함께 입력한다.
- Game 입력:
  - title
  - description
  - participation_type
  - max_explorers
  - audience_enabled
- Treasure 입력:
  - title
  - description
  - reward_type
  - estimated_value
  - usage_note
  - expires_days

URL 예시:
- /host/
- /host/games/
- /host/games/create/
- /host/games/<id>/
- /host/games/<id>/announce/
- /host/participations/<id>/approve/
- /host/participations/<id>/reject/
- /host/games/<id>/hints/create-first/
- /host/hint-requests/<id>/respond/
- /host/claims/<id>/approve/
- /host/claims/<id>/reject/
- /host/certificates/
- /host/certificates/<id>/redeem/
- /host/games/<id>/complete/
- /host/games/<id>/cancel/

정책:
1. 게임 생성 시 status=DRAFT
2. 게임 공표 시 DRAFT -> ANNOUNCED
3. 참가 승인 또는 선착순 자동 확정으로 APPROVED 참가자가 1명 이상이면 Game은 IN_PROGRESS
4. 첫 번째 힌트는 target_participation=None, is_first_hint=True
5. 추가 힌트 응답은 target_participation=요청자 participation
6. 발견 승인 시:
   - TreasureClaim APPROVED
   - TreasureCertificate ISSUED
   - Game COMPLETED
7. 인증서 사용 완료 시:
   - TreasureCertificate REDEEMED

요구사항:
- Bootstrap 5 카드/테이블/badge/alert 사용
- 각 action은 POST로 처리하고 CSRF 보호 적용
- success/error messages 표시
- Host가 본인 게임이 아닌 리소스에 접근하면 403 또는 redirect 처리
- python manage.py check 통과
```
```

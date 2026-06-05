# 15. Codex Backend Step 04 - DRF API & Token Auth

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

Android 앱용 DRF API와 Token Authentication을 구현한다.

## Codex 실행 프롬프트

```text
너는 Django REST Framework API 구현을 담당한다.

전제:
- Django root directory: theTreasure
- Django app: games
- 인증: DRF Token Authentication
- Host 기능은 Django 웹 중심
- Android 앱은 Explorer/Audience 기능 중심
- 기존 웹 기능을 깨뜨리지 않는다.

구현할 API:
1. POST /api/auth/login/
2. GET /api/games/
3. GET /api/games/<game_id>/
4. POST /api/games/<game_id>/join/
5. GET /api/games/<game_id>/my-participation/
6. GET /api/games/<game_id>/hints/
7. POST /api/games/<game_id>/hint-requests/
8. POST /api/games/<game_id>/claims/
9. GET /api/certificates/
10. GET /api/games/<game_id>/audience/status/
11. GET /api/games/<game_id>/audience/events/

API 정책:
- 모든 API는 로그인 필요. 단 /api/auth/login/ 제외.
- /api/games/는 ANNOUNCED 또는 IN_PROGRESS 게임을 반환한다.
- /api/games/<id>/는 게임 상세와 내 참가 상태, 내 인증서 요약을 포함한다.
- /join/:
  - 이미 참가한 경우 기존 participation 반환
  - Game이 ANNOUNCED 또는 IN_PROGRESS일 때만 신청 가능
  - FIRST_COME이면 정원 확인 후 APPROVED
  - APPROVAL이면 REQUESTED
  - APPROVED 참가자가 1명 이상이면 Game 상태를 IN_PROGRESS로 전이
- /my-participation/는 내 participation 반환, 없으면 404 또는 null response 중 일관되게 처리
- /hints/:
  - 내 APPROVED participation 필요
  - PUBLISHED 상태만 반환
  - 공통 힌트(target_participation null) + 내 개인 힌트만 반환
- /hint-requests/:
  - 내 APPROVED participation 필요
  - request_message 저장
  - HintRequest REQUESTED 생성
- /claims/:
  - 내 APPROVED participation 필요
  - multipart claim_message, claim_image 처리
  - TreasureClaim SUBMITTED 생성
- /certificates/:
  - owner=request.user 인증서 목록 반환
- /audience/status/:
  - audience_enabled=True인 게임만 허용
  - 게임 상태, 참가자 수, 발견 신고 수, 인증서 발급 여부 반환
- /audience/events/:
  - audience_enabled=True인 게임만 허용
  - 이벤트 로그 최신순 또는 시간순 반환

구현 파일:
- games/serializers.py
- games/api_views.py
- games/api_urls.py
- config/urls.py include

요구사항:
- 적절한 serializer 작성
- 이미지 URL은 request context를 사용해 absolute URL 가능하면 제공
- 에러 response는 명확한 message 포함
- python manage.py check 통과
```
```

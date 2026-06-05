# 04. Backend Design

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. Backend 목표

Django 기반 백엔드는 다음 기능을 제공한다.

1. Host 웹 UI
2. Explorer/Audience용 DRF API
3. Token Authentication
4. sqlite3 기반 데이터 저장
5. 힌트 이미지와 발견 인증 사진 업로드
6. 게임 상태 전이와 이벤트 로그 기록
7. Swagger/OpenAPI 문서

## 2. Django 앱

```text
Django project: config
Django app: games
```

예상 구조:

```text
theTreasure/
├── manage.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── games/
│   ├── models.py
│   ├── admin.py
│   ├── forms.py
│   ├── views.py
│   ├── api_views.py
│   ├── serializers.py
│   ├── urls.py
│   ├── api_urls.py
│   ├── services.py
│   └── tests.py
├── templates/
│   ├── base.html
│   ├── registration/
│   └── games/
├── static/
├── media/
├── docs/
└── mobile/
```

## 3. 설치 패키지

```bash
pip install django djangorestframework drf-spectacular pillow
```

DRF Token Authentication을 위해 `rest_framework.authtoken`을 사용한다.

## 4. settings.py 핵심 설정

```python
INSTALLED_APPS = [
    # django default apps
    "rest_framework",
    "rest_framework.authtoken",
    "drf_spectacular",
    "games",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
```

## 5. 권한 정책

| 기능 | 권한 |
|---|---|
| 회원가입 | 비로그인 접근 가능 |
| 로그인 | 비로그인 접근 가능 |
| Host 대시보드 | 로그인 필요 |
| 게임 생성 | 로그인 필요 |
| 게임 관리 | 해당 게임 Host만 가능 |
| 참가 승인/거절 | 해당 게임 Host만 가능 |
| 힌트 제공 | 해당 게임 Host만 가능 |
| 발견 승인/거절 | 해당 게임 Host만 가능 |
| 인증서 사용 완료 | 해당 게임 Host만 가능 |
| Game Board API | 로그인 필요 |
| 힌트 API | 참가 확정 Explorer만 가능 |
| 발견 신고 API | 참가 확정 Explorer만 가능 |
| Audience API | 로그인 필요, `audience_enabled=True` 기준 |

## 6. 상태 전이

```text
Game:
DRAFT → ANNOUNCED → IN_PROGRESS → COMPLETED
DRAFT/ANNOUNCED/IN_PROGRESS → CANCELLED

GameParticipation:
REQUESTED → APPROVED
REQUESTED → REJECTED
REQUESTED/APPROVED → CANCELLED

Hint:
DRAFT → PUBLISHED → ARCHIVED

HintRequest:
REQUESTED → RESPONDED
REQUESTED → REJECTED
REQUESTED → CANCELLED

TreasureClaim:
SUBMITTED → APPROVED
SUBMITTED → REJECTED
SUBMITTED → CANCELLED

TreasureCertificate:
ISSUED → REDEEMED
ISSUED → EXPIRED
ISSUED → CANCELLED
```

## 7. 핵심 서비스 함수

`games/services.py`에 상태 전이와 이벤트 로그를 집중시킨다.

추천 함수:

```python
announce_game(game, actor)
join_game(game, explorer)
approve_participation(participation, actor)
reject_participation(participation, actor)
publish_first_hint(hint, actor)
respond_hint_request(hint_request, response_hint, actor)
submit_treasure_claim(game, participation, message, image)
approve_treasure_claim(claim, actor)
reject_treasure_claim(claim, actor)
issue_treasure_certificate(claim, actor)
redeem_certificate(certificate, actor)
complete_game(game, actor, reason)
cancel_game(game, actor, reason)
log_game_event(game, actor, event_type, message, metadata=None)
```

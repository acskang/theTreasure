# 03. System Architecture

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. 전체 구조

```text
Android App
  ├── Explorer 기능
  └── Audience 기능
        │
        │ REST API + Token Authentication
        ▼
Django Backend
  ├── DRF API
  ├── Django Web Host UI
  ├── games app
  ├── sqlite3 DB
  └── MEDIA_ROOT
        │
        ├── media/hints/
        └── media/claims/
```

## 2. Backend 구성

| 구성 | 설명 |
|---|---|
| `config/` | Django 프로젝트 설정 |
| `games/` | 보물찾기 핵심 앱 |
| `templates/` | Bootstrap 5 기반 Host 웹 템플릿 |
| `static/` | CSS/JS/이미지 정적 파일 |
| `media/hints/` | 힌트 이미지 업로드 |
| `media/claims/` | 발견 신고 인증 사진 업로드 |
| `docs/` | 설계서와 Codex 프롬프트 |

## 3. Android 구성

| 구성 | 설명 |
|---|---|
| Kotlin | 앱 구현 언어 |
| Jetpack Compose | UI 구현 |
| Retrofit | REST API 호출 |
| OkHttp | HTTP 클라이언트 |
| Token Storage | 로그인 토큰 저장 |
| BASE_URL | 앱 설정 파일의 서버 주소 상수 |

## 4. 인증 구조

| 대상 | 인증 방식 |
|---|---|
| Django 웹 | Django 기본 세션 로그인 |
| Android 앱 | DRF Token Authentication |
| API 요청 | `Authorization: Token <token>` |

## 5. 데이터 흐름

### 로그인

```text
Android Login Screen
↓ username/password
POST /api/auth/login/
↓ token
Android stores token
```

### Game Board

```text
Android Game Board
↓ Authorization Token
GET /api/games/
↓ announced games
Game Board list
```

### 발견 신고

```text
Explorer claim form
↓ multipart: claim_message + claim_image
POST /api/games/{game_id}/claims/
↓
TreasureClaim SUBMITTED
↓
Host reviews in Django Web
↓
APPROVED
↓
TreasureCertificate ISSUED
↓
Game COMPLETED
```

## 6. MVP 1차 비실시간 구조

MVP 1차 Audience 기능은 WebSocket 없이 REST API 조회로 구현한다.

| 기능 | 방식 |
|---|---|
| 게임 진행 상태 | REST API |
| 이벤트 로그 | REST API |
| 실시간 위치 지도 | 제외 |
| WebSocket | 제외 |

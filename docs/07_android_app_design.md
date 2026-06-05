# 07. Android App Design

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. Android 앱 역할

MVP 1차 Android 앱은 Explorer와 Audience 기능만 제공한다. Host 기능은 Django 웹에서만 제공한다.

## 2. 기술 스택

| 항목 | 결정 |
|---|---|
| 언어 | Kotlin |
| UI | Jetpack Compose |
| 네트워크 | Retrofit + OkHttp |
| 인증 | DRF Token Authentication |
| 서버 주소 | 앱 설정 파일의 BASE_URL 상수 |
| 이미지 업로드 | Multipart |
| 회원가입 | MVP 1차 앱에서는 제외 |

## 3. 앱 화면 목록

1. 로그인 화면
2. Game Board 화면
3. 게임 상세 화면
4. 내 참가 상태 영역
5. 힌트 목록 화면
6. 추가 힌트 요청 화면
7. 보물 발견 신고 화면
8. Audience 진행 상태 화면
9. Audience 이벤트 로그 화면
10. 내 인증서 목록 화면
11. 인증서 상세 화면

## 4. 앱 흐름

```text
LoginScreen
↓
GameBoardScreen
↓
GameDetailScreen
├── 참가하기 → Explorer flow
└── 관전하기 → Audience flow
```

## 5. Login Screen

### 기능

- username 입력
- password 입력
- 로그인 버튼
- 로그인 성공 시 token 저장
- Game Board로 이동

### API

```text
POST /api/auth/login/
```

## 6. Game Board Screen

### 표시 정보

| 항목 | 설명 |
|---|---|
| 게임 제목 | Game.title |
| 게임 설명 요약 | Game.description |
| Host 닉네임 | host username |
| 보물 이름 | Treasure.title |
| 상태 | ANNOUNCED / IN_PROGRESS 등 |
| 참가자 수 | approved_count / max_explorers |
| 참가 방식 | APPROVAL / FIRST_COME |

### API

```text
GET /api/games/
```

## 7. Game Detail Screen

### 표시 정보

```text
게임 제목
게임 설명
Host 닉네임
보물 이름
참가 정원
현재 참가자 수
참가 방식
게임 상태
공표일
첫 번째 힌트 공개 여부
Audience 관전 가능 여부
내 참가 상태
내 인증서 정보
```

### 버튼

| 버튼 | 조건 |
|---|---|
| 참가하기 | 미참가자 |
| 관전하기 | audience_enabled=true |
| 힌트 보기 | 참가 확정자 |
| 추가 힌트 요청 | 참가 확정자 |
| 발견 신고 | 참가 확정자 |

## 8. Hint List Screen

Explorer가 볼 수 있는 힌트:

1. 공개된 공통 힌트
2. 내 개인 힌트

다른 Explorer의 개인 힌트는 표시하지 않는다.

### API

```text
GET /api/games/{game_id}/hints/
```

## 9. Hint Request Screen

### 입력

- 요청 메시지

### API

```text
POST /api/games/{game_id}/hint-requests/
```

## 10. Treasure Claim Screen

### 입력

- 발견 신고 메시지
- 인증 사진 선택 또는 촬영

### API

```text
POST /api/games/{game_id}/claims/
```

multipart/form-data 사용.

## 11. Audience Status Screen

게임 진행 상태를 표시한다.

### API

```text
GET /api/games/{game_id}/audience/status/
```

## 12. Audience Events Screen

게임 이벤트 로그를 시간순으로 표시한다.

### API

```text
GET /api/games/{game_id}/audience/events/
```

## 13. My Certificates Screen

내가 발급받은 Treasure Certificate 목록을 표시한다.

### API

```text
GET /api/certificates/
```

## 14. Android Package 구성 예시

```text
mobile/
├── app/
│   ├── src/main/java/.../
│   │   ├── MainActivity.kt
│   │   ├── data/
│   │   │   ├── api/
│   │   │   ├── model/
│   │   │   └── repository/
│   │   ├── ui/
│   │   │   ├── login/
│   │   │   ├── board/
│   │   │   ├── game/
│   │   │   ├── hints/
│   │   │   ├── claims/
│   │   │   ├── audience/
│   │   │   └── certificates/
│   │   └── navigation/
│   └── build.gradle
└── settings.gradle
```

## 15. BASE_URL

개발 환경 예시:

```kotlin
const val BASE_URL = "http://10.0.2.2:8000/"
```

실제 스마트폰 테스트에서는 Django 서버가 실행 중인 PC/서버 IP 또는 도메인을 사용한다.

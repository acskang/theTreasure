# 20. Codex Android App Prompt

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

`theTreasure/mobile/` 위치에 Kotlin + Jetpack Compose 기반 Android 앱을 구현한다. MVP 1차 앱은 Explorer와 Audience 기능만 제공한다. Host 기능은 제외한다.

## Codex 실행 프롬프트

```text
너는 Android Kotlin 앱 구현을 담당한다.

프로젝트 조건:
- Android 앱 위치: theTreasure/mobile/*
- 언어: Kotlin
- UI: Jetpack Compose
- 네트워크: Retrofit + OkHttp
- 인증: DRF Token Authentication
- 서버 주소: 설정 파일의 BASE_URL 상수
- Host 기능은 Android 앱에서 제외
- Android 앱은 Explorer/Audience 전용
- 기존 파일을 파괴하지 않는다.

백엔드 API:
- POST /api/auth/login/
- GET /api/games/
- GET /api/games/{game_id}/
- POST /api/games/{game_id}/join/
- GET /api/games/{game_id}/my-participation/
- GET /api/games/{game_id}/hints/
- POST /api/games/{game_id}/hint-requests/
- POST /api/games/{game_id}/claims/
- GET /api/certificates/
- GET /api/games/{game_id}/audience/status/
- GET /api/games/{game_id}/audience/events/

앱 화면:
1. LoginScreen
2. GameBoardScreen
3. GameDetailScreen
4. HintListScreen
5. HintRequestScreen
6. TreasureClaimScreen
7. AudienceStatusScreen
8. AudienceEventsScreen
9. MyCertificatesScreen
10. CertificateDetailScreen

앱 흐름:
LoginScreen
↓
GameBoardScreen
↓
GameDetailScreen
├── 참가하기 → join API
├── 힌트 보기 → HintListScreen
├── 추가 힌트 요청 → HintRequestScreen
├── 발견 신고 → TreasureClaimScreen
└── 관전하기 → AudienceStatusScreen → AudienceEventsScreen

구현 요구사항:
1. Retrofit API interface 작성
2. OkHttp Interceptor로 Authorization: Token <token> 헤더 자동 추가
3. Token 저장소 구현
   - 간단히 SharedPreferences 또는 DataStore 사용
4. BASE_URL 상수 파일 작성
   - 개발 기본값: http://10.0.2.2:8000/
5. data model 작성
   - LoginRequest/LoginResponse
   - GameSummary
   - GameDetail
   - Participation
   - Hint
   - HintRequest
   - TreasureClaim
   - Certificate
   - AudienceStatus
   - AudienceEvent
6. Repository 계층 작성
7. ViewModel 작성
8. Jetpack Compose UI 작성
9. Navigation Compose 사용
10. 이미지 업로드 구현
   - claim_message + claim_image multipart
   - 갤러리 이미지 선택 우선 구현
11. 로딩/에러/빈 목록 상태 표시
12. 로그인 실패 메시지 표시
13. API 실패 시 사용자에게 메시지 표시
14. Host 관련 기능은 만들지 않는다.

GameDetailScreen 표시 정보:
- 게임 제목
- 게임 설명
- Host 닉네임
- 보물 이름
- 참가 정원
- 현재 참가자 수
- 참가 방식
- 게임 상태
- 공표일
- 첫 번째 힌트 공개 여부
- Audience 관전 가능 여부
- 내 참가 상태
- 내 인증서 요약

힌트 표시 정책:
- 백엔드에서 반환하는 힌트만 표시
- 공통 힌트 + 내 개인 힌트만 표시됨
- 다른 Explorer의 개인 힌트는 표시하지 않음

인증서 화면:
- 내 인증서 목록
- 인증서 상세
- certificate_code
- status
- issued_at
- expires_at
- usage_note

주의:
- 앱 내 회원가입은 MVP 1차에서 제외한다.
- GPS, 지도, WebSocket, 실시간 위치 관전은 제외한다.
- QR 코드 스캔은 제외한다.
- UI는 단순하고 안정적으로 구현한다.
- 빌드가 가능해야 한다.
```
```

## 완료 기준

- 앱 빌드 성공
- 로그인 성공 후 Game Board 표시
- API 토큰 인증 동작
- 참가 신청 가능
- 힌트 조회 가능
- 추가 힌트 요청 가능
- 발견 신고 multipart 업로드 가능
- Audience 상태/이벤트 조회 가능
- 인증서 목록 조회 가능

# 09. Android Screen Design

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. Navigation

추천 Navigation Route:

```text
login
game_board
game_detail/{gameId}
hints/{gameId}
hint_request/{gameId}
claim/{gameId}
audience_status/{gameId}
audience_events/{gameId}
certificates
certificate_detail/{certificateId}
```

## 2. LoginScreen

### UI

- 앱 제목
- username TextField
- password TextField
- Login Button
- error message

### 성공 처리

- token 저장
- GameBoardScreen 이동

## 3. GameBoardScreen

### UI

- Top App Bar
- Game Card 목록
- 새로고침
- 내 인증서 버튼

### Game Card

- title
- treasure_title
- status badge
- approved_count / max_explorers
- participation_type
- audience_enabled 표시

## 4. GameDetailScreen

### UI 섹션

1. 게임 기본 정보
2. 보물 정보 요약
3. 참가 현황
4. 내 참가 상태
5. 액션 버튼

### 버튼 정책

| 상태 | 버튼 |
|---|---|
| 미참가 | 참가하기 |
| REQUESTED | 승인 대기 표시 |
| APPROVED | 힌트 보기, 추가 힌트 요청, 발견 신고 |
| audience_enabled | 관전하기 |

## 5. HintListScreen

### UI

- 힌트 카드 목록
- title
- content_text
- image
- published_at
- first hint badge
- personal hint badge

## 6. HintRequestScreen

### UI

- 요청 메시지 입력
- 제출 버튼
- 제출 완료 메시지

## 7. TreasureClaimScreen

### UI

- 신고 메시지 입력
- 사진 선택 버튼
- 선택한 이미지 미리보기
- 제출 버튼

### 권한

- Android 이미지 선택 권한 처리
- 카메라 촬영은 MVP에서 선택 구현, 기본은 갤러리 선택도 가능

## 8. AudienceStatusScreen

### UI

- 게임 제목
- 상태
- 참가자 수
- 첫 힌트 공개 여부
- 발견 신고 수
- 인증서 발급 여부
- 완료 시각
- 이벤트 로그 보기 버튼

## 9. AudienceEventsScreen

### UI

- 이벤트 로그 리스트
- event_type badge
- message
- created_at

## 10. MyCertificatesScreen

### UI

- 인증서 목록
- treasure_title
- game_title
- certificate_code
- status badge
- issued_at
- expires_at

## 11. CertificateDetailScreen

### UI

- 보물명
- 게임명
- 인증 코드
- 상태
- 발급일
- 만료일
- 사용 안내

## 12. 상태 표시 규칙

| 상태 | 표시 |
|---|---|
| DRAFT | 작성 중 |
| ANNOUNCED | 공표됨 |
| IN_PROGRESS | 진행 중 |
| COMPLETED | 종료됨 |
| CANCELLED | 취소됨 |
| REQUESTED | 요청됨 |
| APPROVED | 승인됨 |
| REJECTED | 거절됨 |
| ISSUED | 발급됨 |
| REDEEMED | 사용 완료 |
| EXPIRED | 만료 |

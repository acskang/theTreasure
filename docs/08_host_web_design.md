# 08. Host Web Design

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. Host 웹 목표

Host 웹은 Django Template + Bootstrap 5 기반 관리자형 UI로 구현한다. 로그인한 사용자는 누구나 Host 기능을 사용할 수 있고, 자신이 만든 게임만 관리할 수 있다.

## 2. 화면 목록

1. Host 대시보드
2. 내 게임 목록
3. 게임 생성 화면
4. 게임 상세/관리 화면
5. 보물 등록/수정 영역
6. 게임 공표 버튼
7. 참가 신청자 목록
8. 참가 승인/거절 기능
9. 첫 번째 힌트 등록/공개 화면
10. 추가 힌트 요청 목록
11. 추가 힌트 제공 화면
12. 발견 신고 목록
13. 발견 승인/거절 기능
14. Treasure Certificate 목록
15. Treasure Certificate 사용 완료 처리
16. 게임 수동 종료 버튼
17. 이벤트 로그 화면

## 3. 공통 UI

- Bootstrap 5 CDN 사용 가능
- 상단 Navbar
- 로그인/로그아웃 링크
- Host Dashboard 링크
- 내 게임 목록 링크
- 인증서 목록 링크
- 메시지 alert 표시
- 카드형 레이아웃
- 테이블형 목록
- 상태 badge 사용

## 4. 게임 생성 화면

한 화면에서 Game과 Treasure 정보를 함께 입력한다.

### Game 입력

| 필드 | 설명 |
|---|---|
| title | 게임 제목 |
| description | 게임 설명 |
| participation_type | APPROVAL / FIRST_COME |
| max_explorers | 참가 정원 |
| audience_enabled | Audience 관전 허용 여부 |

### Treasure 입력

| 필드 | 설명 |
|---|---|
| title | 보물 이름 |
| description | 보물 설명 |
| reward_type | VOUCHER / PRODUCT / COUPON / ETC |
| estimated_value | 예상 가치 |
| usage_note | 사용 안내 |
| expires_days | 인증서 발급 후 만료일수 |

## 5. 게임 상세/관리 화면

### 표시 정보

- 게임 제목
- 게임 상태
- 참가 방식
- 참가 정원
- 현재 승인 참가자 수
- 보물 정보
- 첫 번째 힌트 정보
- 추가 힌트 요청 목록
- 발견 신고 목록
- 인증서 정보
- 이벤트 로그

### 액션 버튼

| 버튼 | 조건 | 결과 |
|---|---|---|
| 게임 공표 | DRAFT | ANNOUNCED |
| 참가 승인 | REQUESTED participation | APPROVED |
| 참가 거절 | REQUESTED participation | REJECTED |
| 첫 힌트 공개 | DRAFT hint | PUBLISHED |
| 추가 힌트 제공 | REQUESTED hint request | RESPONDED |
| 발견 승인 | SUBMITTED claim | APPROVED + certificate issued + game completed |
| 발견 거절 | SUBMITTED claim | REJECTED |
| 인증서 사용 완료 | ISSUED certificate | REDEEMED |
| 게임 수동 종료 | ANNOUNCED/IN_PROGRESS | COMPLETED |
| 게임 취소 | DRAFT/ANNOUNCED/IN_PROGRESS | CANCELLED |

## 6. 참가 신청자 목록

| 항목 | 설명 |
|---|---|
| Explorer username | 신청자 |
| status | REQUESTED/APPROVED/REJECTED |
| requested_at | 신청 시각 |
| action | 승인/거절 버튼 |

## 7. 힌트 관리

### 첫 번째 힌트

- 공통 힌트
- `is_first_hint=True`
- `target_participation=None`
- PUBLISHED 상태가 되면 참가 확정자에게 공개

### 추가 힌트

- HintRequest 상세에서 Host가 응답
- 새 Hint 생성
- `target_participation=요청자의 participation`
- HintRequest.response_hint에 연결
- HintRequest.status=RESPONDED

## 8. 발견 신고 관리

Host는 다음 정보를 보고 승인/거절한다.

| 항목 | 설명 |
|---|---|
| Explorer | 신고자 |
| claim_message | 신고 메시지 |
| claim_image | 인증 사진 |
| status | SUBMITTED/APPROVED/REJECTED |
| created_at | 신고 시각 |

승인 시:

```text
TreasureClaim APPROVED
↓
TreasureCertificate ISSUED
↓
Game COMPLETED
↓
GameEventLog 기록
```

## 9. 인증서 관리

Host는 자신의 게임에서 발급된 인증서를 확인하고 사용 완료 처리할 수 있다.

| 항목 | 설명 |
|---|---|
| certificate_code | 고유 코드 |
| owner | Explorer |
| treasure | 보물 |
| status | ISSUED/REDEEMED/EXPIRED/CANCELLED |
| issued_at | 발급 시각 |
| expires_at | 만료 시각 |
| redeemed_at | 사용 완료 시각 |

## 10. URL 예시

```text
/accounts/signup/
/accounts/login/
/accounts/logout/

/host/
 /host/games/
 /host/games/create/
 /host/games/<id>/
 /host/games/<id>/announce/
 /host/participations/<id>/approve/
 /host/participations/<id>/reject/
 /host/games/<id>/hints/create-first/
 /host/hint-requests/<id>/respond/
 /host/claims/<id>/approve/
 /host/claims/<id>/reject/
 /host/certificates/
 /host/certificates/<id>/redeem/
 /host/games/<id>/complete/
 /host/games/<id>/cancel/
```

# 25. theTreasure Web & Android UX Design Spec - Unified

## 1. 목적

이 문서는 첨부된 `web_design_ux_spec.md`의 UX 원칙을 보물찾기 서비스 `theTreasure`에 맞게 통합한 설계서이다. 기존 25번 문서에 없거나 약했던 다음 내용을 보강한다.

- `html[data-theme]` 기반 default/dark theme
- `localStorage.theme` 기반 theme 저장
- `static/js/theme.js`와 초기 깜빡임 방지 스크립트
- Header theme toggle, `aria-pressed`, hit area 확대
- Manual 문서 브라우저 화면
- Manual sidebar localStorage 상태 저장
- dark mode navbar hamburger 가시성
- 상태 배지 한국어 병기
- `td[data-label]` 기반 모바일 테이블 카드화
- 이미지 중심 화면의 원본 열기/확대/다운로드 원칙
- 필터 화면의 초기화 action
- 접근성: skip link, `main#main-content`, focus-visible, form label, aria
- 화면 추가 시 구현 가이드라인

## 2. 서비스 UX 성격

theTreasure 웹은 Host가 실제 보물찾기 게임을 운영하는 **따뜻한 어드벤처 운영 콘솔**이다.

핵심 루프:

```text
Host Dashboard
→ My Games
→ Game Detail
→ 참가 승인
→ 게임 시작
→ 힌트/직소퍼즐 관리
→ 발견 신고 승인
→ Treasure Certificate 관리
→ Event Log 확인
```

Android 핵심 루프:

```text
Login
→ Game Board
→ Game Detail
→ 참가 신청
→ Hint List + Jigsaw Board
→ 추가 힌트 요청
→ 발견 신고
→ 내 인증서 확인
```

## 3. 정보 구조

### Public/Auth

```text
Home
Login
Signup
Manual
Swagger/OpenAPI
Admin
```

### Host Web

```text
Host Dashboard
My Games
Game Create
Game Detail / Manage
Participants
First Hint
Hint Requests
Treasure Claims
Certificates
Jigsaw Hint Library
Jigsaw Hint Create
Jigsaw Hint Detail
Event Logs
```

### Android

```text
Login
Game Board
Game Detail
Hint List
  ├── Jigsaw Board Section
  └── Normal Hint List
Hint Request
Treasure Claim
Audience Status
Audience Events
My Certificates
Certificate Detail
```

## 4. Visual Identity

브랜드:

```text
🧭 theTreasure
Treasure Hunt Operations
```

키워드:

```text
Warm
Adventure
Operations
Clear Status
Mobile Friendly
```

## 5. Theme & Color System

### 5.1 Theme 정책

| 항목 | 정책 |
|---|---|
| HTML attribute | `html[data-theme]` |
| 지원값 | `default`, `dark` |
| 저장소 | `localStorage.theme` |
| JS | `static/js/theme.js` |
| 초기 깜빡임 방지 | `templates/base.html` head에서 저장된 theme 즉시 적용 |
| Toggle | Header 브랜드 근처 swatch toggle |
| 접근성 | `role="group"`, `aria-label`, `aria-pressed` |

### 5.2 Default Theme Tokens

```css
:root,
html[data-theme="default"] {
  --bg: #f7f1e3;
  --bg-top: rgba(255, 255, 255, 0.82);
  --bg-bottom: #f8f4ea;
  --surface: #fffaf3;
  --surface-strong: #ffffff;
  --surface-muted: #f4ead8;
  --border: #ded4c6;
  --text: #1d2430;
  --muted: #5c6675;
  --link: #115e59;
  --accent: #0f766e;
  --accent-strong: #115e59;
  --accent-soft: #d9f3ef;
  --treasure: #b7791f;
  --danger: #b91c1c;
  --warning: #b45309;
  --success: #047857;
  --info: #2563eb;
  --header-bg: rgba(255, 253, 248, 0.92);
}
```

### 5.3 Dark Theme Tokens

```css
html[data-theme="dark"] {
  --bg: #111827;
  --bg-top: rgba(30, 41, 59, 0.5);
  --bg-bottom: #0b1120;
  --surface: #172033;
  --surface-strong: #1f2937;
  --surface-muted: #223045;
  --border: #374151;
  --text: #f9fafb;
  --muted: #cbd5e1;
  --link: #93c5fd;
  --accent: #14b8a6;
  --accent-strong: #5eead4;
  --accent-soft: rgba(20,184,166,0.16);
  --treasure: #fbbf24;
  --danger: #f87171;
  --warning: #f59e0b;
  --success: #34d399;
  --info: #60a5fa;
  --header-bg: rgba(17, 24, 39, 0.92);
}
```

### 5.4 Dark Mode 주의사항

- 어두운 surface 위에는 밝은 `--text`를 사용한다.
- table header/body 대비를 반드시 확인한다.
- Bootstrap navbar hamburger icon은 dark mode에서 보이도록 별도 처리한다.
- theme toggle은 최소 36px, 권장 44px hit area를 갖는다.

## 6. Typography

```css
"Segoe UI", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif
```

- body line-height 1.6
- page title letter-spacing -0.03em
- eyebrow uppercase, letter-spacing 0.08em, weight 700
- 상태값은 `CODE · 한국어`로 병기한다.

## 7. Component System

### Buttons

| Class | 용도 |
|---|---|
| `.button` | 기본 CTA |
| `.button-secondary` | 보조 액션 |
| `.button-compact` | 작은 액션 |
| `.button-danger` | 위험/취소 |
| `.button-treasure` | 보물/인증서 강조 |

### Status Badge

상태는 `status-pill`로 통일한다.

예:

```text
DRAFT · 작성 중
ANNOUNCED · 공표됨
IN_PROGRESS · 진행 중
CONFIRMED · 확정됨
FIRST_HINT · 첫 조각
EXTRA_HINT · 추가 조각
ISSUED · 발급됨
REDEEMED · 사용 완료
```

### Data Table

- 모든 `td`에 `data-label`을 넣는다.
- 모바일에서는 table row가 카드처럼 보여야 한다.
- 긴 값은 monospace, 축약, copy affordance를 고려한다.

### Empty State

다음 3요소 포함:

```text
무엇이 비어 있는지
왜 비어 있는지
다음 행동 CTA
```

## 8. Manual 화면 설계

theTreasure는 `/manual/` 문서 브라우저를 제공한다.

문서 원본:

```text
/home/cskang/ganzskang/theTreasure/docs/*
```

구성:

1. 상단 hero와 문서/분류 통계
2. 문서 분류 select
3. 문서 select
4. 문서 내용 검색 input
5. 좌측 문서 목록 sidebar
6. 우측 문서 viewer
7. 원문 보기 링크
8. sidebar 접기/펼치기 상태 저장

정책:

- `docs/` 디렉터리 밖 파일은 열 수 없다.
- 지원 확장자: `.md`, `.txt`, `.yml`, `.yaml`
- 숫자 prefix를 문서 분류로 사용
- path normalization 필요
- custom template tag에 의존하지 말고 view context에서 렌더링한다.

## 9. 화면별 UX 보강

### Host Dashboard

KPI:
- My Games
- Announced
- In Progress
- Pending Joins
- Hint Requests
- Claims
- Certificates
- Jigsaw Templates

Quick Actions:
- 새 게임 만들기
- 직소퍼즐 힌트 만들기
- 내 게임 보기
- 인증서 보기
- 매뉴얼 보기

### My Games

Quick filters:
- 작성 중
- 공표됨
- 진행 중
- 종료됨
- 승인 대기 있음
- 발견 신고 있음

Columns:
- Title
- Status
- Treasure
- Participants
- Hint
- Jigsaw
- Claims
- Certificates
- Created
- Actions

### Game Detail

상태별 CTA:

| 조건 | CTA |
|---|---|
| DRAFT | 게임 공표 |
| ANNOUNCED + 승인 참가자 + 첫 힌트 | 게임 시작 |
| IN_PROGRESS | 발견 신고 확인 |
| COMPLETED | 인증서 확인 |

섹션:
- Game summary
- Treasure summary
- Participants
- First Hint / Jigsaw Hint
- Hint Requests
- Treasure Claims
- Certificates
- Event Logs

### Jigsaw Hint Detail

- Original image preview + 원본 열기
- Cropped image preview + 원본 열기
- Final hint image preview + 원본 열기
- Selected piece preview
- Piece grid
- selected/confirmed/unlocked 상태 강조

### Hint Response

- Request summary
- Response text/image form
- Jigsaw piece selector
- Already unlocked pieces
- Submit

### Certificates

- Code
- Game
- Treasure
- Owner
- Status
- Issued
- Expires
- Redeemed
- Actions
- ISSUED만 사용 완료 버튼 표시
- confirm 필수

## 10. Android UX 보강

### Compose Color Tokens

```kotlin
val TreasureBackground = Color(0xFFF7F1E3)
val TreasureSurface = Color(0xFFFFFAF3)
val TreasureSurfaceStrong = Color(0xFFFFFFFF)
val TreasureText = Color(0xFF1D2430)
val TreasureMuted = Color(0xFF5C6675)
val TreasureAccent = Color(0xFF0F766E)
val TreasureAccentStrong = Color(0xFF115E59)
val TreasureGold = Color(0xFFB7791F)
val TreasureBorder = Color(0xFFDED4C6)
val TreasureDanger = Color(0xFFB91C1C)
val TreasureSuccess = Color(0xFF047857)
val TreasureWarning = Color(0xFFB45309)
val TreasureInfo = Color(0xFF2563EB)
```

공통 컴포넌트:
- TreasureCard
- StatusBadge
- PrimaryButton
- SecondaryButton
- EmptyState
- SectionHeader
- InfoRow
- JigsawBoard
- JigsawCell

### Hint List + Jigsaw Board

```text
Jigsaw Board Section
Normal Hint List
```

- 공개 조각: image_url
- 잠긴 조각: gray box + lock icon
- contentDescription 필수

## 11. 접근성

Django:
- `lang="ko"`
- skip link
- `main#main-content`
- `tabindex="-1"` where needed
- nav `aria-label`
- theme toggle `role="group"`, `aria-pressed`, `aria-label`
- sidebar toggle `aria-expanded`
- 이미지 alt
- focus-visible outline
- breadcrumb `aria-current`
- form label 연결
- 상태는 색상+텍스트 병기

Android:
- locked piece contentDescription
- unlocked piece contentDescription
- error text 표시
- 터치 영역 확보

## 12. 구현 완료 기준

1. 25/26/27 문서가 통합 설계 기준으로 업데이트됨
2. Django 공통 디자인 토큰 적용
3. Header/Nav/Footer 보강
4. Theme toggle default/dark 지원
5. Manual 화면 추가 또는 보강
6. Dashboard KPI/Quick Action 보강
7. My Games 필터/상태 배지/모바일 테이블 보강
8. Game Detail 상태별 CTA와 섹션 구조 개선
9. Jigsaw Library/Detail UI 보강
10. Hint Response 조각 선택 UI 보강
11. Certificate 화면 보강
12. Login/Signup 카드형 UX 보강
13. Android Compose Theme 보강
14. Android Jigsaw Board UI 보강
15. 접근성 기본 규칙 반영
16. `python3 manage.py check`, `python3 manage.py test`, `./gradlew assembleDebug` 통과

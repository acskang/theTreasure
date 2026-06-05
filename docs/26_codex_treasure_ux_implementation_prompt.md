# 26. Codex Treasure UX Implementation Prompt - Unified

## Codex 실행 프롬프트

```text
너는 현재 `theTreasure` 프로젝트의 Django 웹과 Android 앱 UI/UX를 보강하는 Codex 개발자이다.

현재 작업 위치는 Django root directory인 `theTreasure/`이다.

이번 작업은 25/26/27 UX 문서 통일화 후, 그 통합 설계에 맞춰 화면을 보강하는 작업이다.

먼저 아래 문서를 순서대로 읽어라.

- ./docs/25_treasure_ux_design_spec.md
- ./docs/26_codex_treasure_ux_implementation_prompt.md
- ./docs/27_codex_treasure_ux_screen_flow_test_prompt.md
- ./docs/23_jigsaw_unlock_board_design.md
- ./docs/24_codex_jigsaw_unlock_board_prompt.md
- ./docs/21_jigsaw_hint_design.md
- ./docs/04_backend_design.md
- ./docs/07_android_app_design.md
- ./docs/09_android_screen_design.md
- ./docs/10_security_privacy_design.md

목표:
첨부 UX 설계서의 누락 요소까지 반영된 25번 통합 설계서에 맞춰 Django Host Web과 Android Explorer/Audience 앱 화면을 보강한다.

원칙:
- 기능을 새로 늘리는 작업이 아니다.
- 모델/비즈니스 로직은 UX에 반드시 필요한 최소 범위에서만 수정한다.
- GPS, WebSocket, QR, 실제 직소퍼즐 모양, Android Host 기능은 추가하지 않는다.
- 기존 API 응답 구조를 불필요하게 변경하지 않는다.
- 기존 기능과 테스트가 깨지면 안 된다.

1. 문서 통일화 확인

25/26/27 문서가 다음 내용을 포함하는지 확인하고, 누락되면 먼저 보강하라.

- default/dark theme 정책
- html[data-theme] 기반 theme
- localStorage.theme
- static/js/theme.js
- Header theme toggle
- theme toggle aria-pressed
- Manual 화면 UX
- Manual sidebar localStorage
- status badge 한국어 병기
- data-label 모바일 테이블
- image original/open/preview rule
- filter reset action
- theme toggle hit area
- dark mode navbar hamburger 가시성
- 접근성 규칙

2. Django 공통 Theme 구현

탐색 대상:
- templates/base.html
- static/css/*
- static/js/*
- templates/games/*
- templates/registration/*
- templates/manual/*

공통 CSS는 기존 구조에 맞추되, 가능하면 `static/css/thetreasure.css`에 통합하라.

반드시 해결할 문제:
- 어두운 배경 위 검은 글자
- table header와 body 대비 부족
- 과도하게 튀는 CTA 색
- 카드/버튼/폼 색상 불일치
- dark theme에서 navbar hamburger가 안 보이는 문제

3. Theme JS

`static/js/theme.js`를 확인하고 없으면 만든다.

요구사항:
- `localStorage.theme`
- `html[data-theme]`
- default/dark
- base.html head에서 초기 theme 즉시 적용
- toggle button `aria-pressed`
- hit area 최소 36px 이상

4. Base Layout

`templates/base.html` 보강:
- lang="ko"
- skip link
- main#main-content
- nav aria-label
- brand: 🧭 theTreasure / Treasure Hunt Operations
- nav: Dashboard, My Games, Jigsaw Hints, Certificates, Manual, API Docs, Admin
- 권한별 노출 유지
- footer 추가

5. Manual 화면

없으면 구현하고, 있으면 보강한다.

URL:
- /manual/

요구사항:
- 로그인 필요
- docs/* 문서 브라우저
- docs 밖 파일 접근 차단
- 지원 확장자: .md, .txt, .yml, .yaml
- 상단 hero와 문서 통계
- 문서 분류 select
- 문서 select
- 검색 input
- 좌측 문서 목록 sidebar
- 우측 viewer
- 원문 보기 링크
- sidebar 접기/펼치기
- sidebar 상태 localStorage 저장
- custom template tag에 의존하지 말고 view context로 렌더링
- aria-expanded

추천 파일:
- games/manual_services.py
- games/manual_views.py
- games/manual_urls.py
- templates/manual/manual.html
- static/js/manual-controls.js

6. 공통 컴포넌트 CSS

다음 클래스를 구현/정리한다.

- .container / .app-container
- .hero
- .page-section
- .info-card
- .stat-card
- .dashboard-card
- .dashboard-list-card
- .button
- .button-secondary
- .button-compact
- .button-danger
- .button-treasure
- .status-pill
- .empty-state
- .form-control
- .form-select
- .table-responsive
- .data-table
- .auth-shell
- .auth-card
- .jigsaw-grid
- .jigsaw-piece
- .jigsaw-piece.locked
- .jigsaw-piece.selected
- .jigsaw-piece.unlocked

7. Status Badge

가능하면 include/helper를 만든다.

예:
- templates/includes/status_badge.html

형식:
- `CODE · 한국어`

지원:
- Game
- Participation
- Hint
- HintRequest
- TreasureClaim
- TreasureCertificate
- JigsawHintTemplate
- JigsawPieceUnlock

8. 주요 화면 보강

Host Dashboard:
- KPI cards
- Quick Actions
- Pending Actions
- Recent Event Logs

My Games:
- quick filters
- data-label
- status badge
- jigsaw/certificate/claim summary
- empty state

Game Detail:
- status badge
- treasure summary
- state-based primary CTA
- action panel
- 주요 섹션 카드화
- danger action confirm

Jigsaw:
- library list
- create form
- detail
- original/cropped/final preview
- 원본 열기
- selected piece preview
- piece grid

Hint Response:
- request summary card
- response form
- jigsaw piece selector
- already unlocked indication
- disabled unlocked pieces
- one optional piece selection

Certificates:
- list/detail
- status badge
- monospace certificate code
- copy affordance 가능하면 구현
- ISSUED만 redeem button
- redeem confirm

Login/Signup:
- auth-shell
- auth-card
- error/field error
- next hidden field 유지
- 설명 문구

9. Android UX

Android 위치: ./mobile/*

보강:
- Compose color tokens
- TreasureCard
- StatusBadge
- PrimaryButton
- SecondaryButton
- EmptyState
- SectionHeader
- InfoRow
- JigsawBoard
- JigsawCell

화면:
- LoginScreen
- GameBoardScreen
- GameDetailScreen
- HintListScreen
- HintRequestScreen
- TreasureClaimScreen
- AudienceStatusScreen
- AudienceEventsScreen
- MyCertificatesScreen
- CertificateDetailScreen

HintListScreen:
- Jigsaw Board Section
- progress: unlocked_count / total_pieces
- 공개 조각 image
- 잠긴 조각 gray box + lock icon
- contentDescription

10. 접근성/반응형

확인:
- lang="ko"
- skip link
- main#main-content
- focus-visible
- form label
- image alt
- aria-current
- aria-expanded
- aria-pressed
- data-label
- button hit area
- Android contentDescription

11. 검증

Backend:
python3 manage.py check
python3 manage.py test
python3 manage.py spectacular --file schema.yml
python3 manage.py makemigrations --check --dry-run

Android:
cd mobile
./gradlew assembleDebug

12. 최종 보고 형식

[theTreasure UX 통합 문서 반영 및 화면 보강 결과]

1. 문서 통일화
- 25번:
- 26번:
- 27번:

2. Django Web 변경
- Theme:
- Base layout:
- Manual:
- Status badge:
- Dashboard:
- My Games:
- Game Detail:
- Jigsaw:
- Hint Response:
- Certificates:
- Login/Signup:

3. Android 변경
- Theme:
- Components:
- Screens:
- Jigsaw Board:

4. 접근성/반응형
- 내용:

5. 테스트/검증
- check:
- test:
- spectacular:
- makemigrations --check:
- assembleDebug:

6. 변경 파일
- 파일 목록:

7. 남은 리스크
- 항목:

8. 다음 단계
- 27번 문서 기준 실제 화면 흐름 검수 가능 여부:
```

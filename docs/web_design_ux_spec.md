# thePET 웹디자인 UX 설계서

작성일: 2026-06-04  
분석 대상:

- 로컬 Django 프로젝트: `/home/cskang/ganzskang/thePET`
- 실제 서비스 URL: `https://pet.thesysm.com/`
- 주요 Django 앱: `web-api`
- 보조 분석 대상: `petlens` 내부 ML 워크벤치

## 1. 분석 범위

이 문서는 실제 배포 URL `pet.thesysm.com`에서 확인되는 `web-api` 운영 화면을 중심으로 작성한다.

`thePET` 저장소에는 다음 하위 시스템이 있다.

| 영역 | 역할 | 디자인 분석 반영 |
| --- | --- | --- |
| `web-api` | 모바일 업로드 이미지 인식 결과, 스마트라벨, 운영자 보정 관리 | 주 분석 대상 |
| `petlens` | 모델 학습/추론/데이터셋 관리용 내부 ML 워크벤치 | 보조 분석 대상 |
| `augmentation` | 데이터셋 증강/YOLO 학습 워크벤치 | 문맥만 참조 |
| `mobile` | Android 앱 | 웹 UX 분석 범위 밖 |

실제 `pet.thesysm.com/` 루트는 `web-api/templates/home.html`과 `web-api/static/css/base.css`, `web-api/static/css/dashboard.css`를 기반으로 렌더링된다.

## 2. 서비스 UX 성격

thePET 웹은 일반 소비자용 랜딩 페이지가 아니라 내부 운영 대시보드다.

핵심 사용자는 다음과 같다.

| 사용자 | 목적 |
| --- | --- |
| 비로그인 방문자 | 서비스 개요와 인식 이력 진입점 확인 |
| 스태프 운영자 | Recognition History 확인, 문제 사례 필터링, 상세 검토, 수동 보정 |
| 슈퍼유저 | Swagger, Django Admin, 운영 로그 접근 |

웹의 핵심 UX는 다음 루프를 지원한다.

```text
홈에서 핵심 지표 확인
→ Recognition History 진입
→ 필터로 검토 대상 좁히기
→ 상세 화면에서 이미지/인식 결과/스마트라벨 확인
→ 수동 보정 저장
→ 필요 시 로그/Swagger/Admin으로 확장 확인
```

## 3. 정보 구조

### 3.1 공개 홈

루트 화면은 다음 블록으로 구성된다.

1. Header
2. Hero
3. Feature cards
4. System Overview KPI
5. Recent Activity table
6. Footer

현재 실제 배포 홈에서 확인된 주요 문구:

- `thePET Operations`
- `페트병 인식 결과와 스마트라벨 데이터를 한 화면에서 검토합니다`
- `Products`
- `Smart Labels`
- `Recognition History`
- `Needs Review`
- `Recent Activity`

홈은 제품 홍보보다 운영 현황 파악에 초점을 둔다. 첫 화면에서 서비스 정체성, 주요 진입 CTA, 시스템 상태 수치를 한 번에 보여준다.

### 3.2 Recognition History

스태프 전용 화면이다. 비로그인 접근 시 `/login/?next=/dashboard/history/`로 이동한다.

주요 구성:

- 필터 섹션
  - Status
  - Product Name
  - Device ID
  - 필터 적용 / 초기화
- 결과 테이블
  - ID
  - Image
  - Status
  - Manufacturer
  - Brand
  - Product
  - Confidence
  - Device ID
  - Device Model
  - OS Version
  - Created
  - Detail action

운영자가 “오늘 무엇을 봐야 하는가”를 빠르게 좁히는 데 초점을 둔 구조다.

### 3.3 Recognition Detail

스태프 전용 상세 화면이다.

주요 구성:

- 상세 헤더
  - Recognition ID
  - Status badge
  - 목록으로 버튼
  - Confidence / Reviewed By / Reviewed At
- 본문 2단 레이아웃
  - 좌측 메인: 업로드 이미지, 인식 요약, 제품 정보, 스마트라벨, raw JSON
  - 우측 sticky 패널: 수동 보정 form

상세 화면은 “검토 자료”와 “수정 액션”을 동시에 노출한다. 운영자는 이미지를 보면서 우측에서 제품/상태/메모를 바로 수정할 수 있다.

### 3.4 Manual

로그인 필요 화면이다.

주요 구성:

- 상단 문서 선택/검색 toolbar
- staff 전용 APK 다운로드 패널
- 좌측 문서 트리
- 우측 문서 뷰어
- OpenAPI/YAML/Markdown 렌더링 분기

Manual 화면은 운영 대시보드라기보다 내부 문서 브라우저다. 홈/이력 화면과 같은 카드, 배지, 표면 토큰을 공유하되, 정보 탐색을 위해 좌측 사이드바와 문서 뷰어 구조를 사용한다.

### 3.5 Login

로그인 화면은 `auth-shell`로 폭을 제한한 단일 카드형 화면이다.

구성:

- Eyebrow: `Sign In`
- 제목: `thePET 운영 화면 로그인`
- 설명
- 아이디 / 비밀번호 field
- 로그인 버튼
- form error message

## 4. Visual Identity

### 4.1 전체 인상

`web-api` 디자인은 “따뜻한 운영 콘솔”에 가깝다.

일반적인 SaaS 관리자 화면처럼 정보 밀도와 표 기반 관리를 유지하면서도, 차가운 회색/파랑 일변도가 아니라 크림 계열 배경과 청록 accent를 사용해 재활용/환경/페트병 서비스 맥락을 암시한다.

### 4.2 브랜드 요소

Header의 브랜드는 다음으로 구성된다.

- 로고 이미지: `web-api/static/images/logo.png`
- Wordmark: `thePET`
- 로고 크기: 36px
- Wordmark weight: 800

브랜드는 큰 Hero 이미지보다 상단 고정 식별자로 작동한다. 운영 도구이므로 과도한 브랜딩보다 명확한 서비스 식별이 우선이다.

## 5. 색상 시스템

색상은 CSS custom properties로 정의되어 있으며 light/dark theme을 모두 지원한다.

### 5.1 Light theme

주요 토큰:

| 토큰 | 값 | 용도 |
| --- | --- | --- |
| `--bg` | `#f7f1e3` | 페이지 기본 배경 |
| `--bg-bottom` | `#f8f4ea` | 배경 하단 |
| `--surface` | `#fffaf3` | 일반 표면 |
| `--surface-strong` | `#ffffff` | 카드/주요 표면 |
| `--surface-muted` | `#f4ead8` | 보조 표면 |
| `--border` | `#ded4c6` | 경계선 |
| `--text` | `#1d2430` | 본문 텍스트 |
| `--muted` | `#5c6675` | 보조 텍스트 |
| `--accent` | `#0f766e` | CTA / 강조 |
| `--accent-strong` | `#115e59` | 강조 텍스트 |
| `--accent-soft` | `#d9f3ef` | 활성 nav / accent badge |

배경은 단색이 아니라 다음 레이어를 사용한다.

```css
radial-gradient(circle at top left, var(--bg-top), transparent 35%),
linear-gradient(180deg, var(--surface-muted) 0%, var(--bg) 35%, var(--bg-bottom) 100%)
```

이는 화면 상단에 부드러운 밝기를 주고, 콘텐츠 카드가 떠 있는 느낌을 만든다.

### 5.2 Dark theme

Dark theme 주요 토큰:

| 토큰 | 값 |
| --- | --- |
| `--bg` | `#111827` |
| `--bg-bottom` | `#0b1120` |
| `--surface` | `#172033` |
| `--surface-strong` | `#1f2937` |
| `--border` | `#374151` |
| `--text` | `#f9fafb` |
| `--muted` | `#cbd5e1` |
| `--accent` | `#14b8a6` |
| `--accent-strong` | `#5eead4` |

Dark theme은 단순 색상 반전이 아니라 카드, 테이블 hover, 상태 배지까지 별도 토큰을 둔다. 운영자가 장시간 모니터링할 때 눈부심을 줄이는 목적에 적합하다.

### 5.3 상태 색상

상태는 `status-pill`로 표현된다.

| 상태 | 색상 톤 | 용도 |
| --- | --- | --- |
| `RECOGNIZED`, `SUCCESS` | green / success | 정상 인식 |
| `LOW_CONFIDENCE`, `DECODE_FAILED` | yellow / warning | 검토 필요 |
| `ERROR` | red / error | 오류 |
| `NOT_FOUND`, `INVALID_IMAGE`, `UPLOADED` | gray / muted | 미확정/중립 |
| `MANUAL_REVIEWED` | teal / accent | 운영자 보정 완료 |
| `PROCESSING` | blue / info | 처리 중 |

상태는 텍스트만으로도 의미를 알 수 있지만, 색상으로 빠른 스캔을 보조한다.

## 6. 타이포그래피

폰트 스택:

```css
"Segoe UI", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif
```

특징:

- 한국어 운영 화면에 적합한 시스템 폰트 우선 전략
- 외부 웹폰트 의존 없음
- 본문 line-height 1.6
- Hero/Section heading은 `letter-spacing: -0.03em`
- Eyebrow는 uppercase, letter-spacing 0.08em, weight 700

텍스트 계층:

| 요소 | 역할 |
| --- | --- |
| Hero h1 | 화면 목적을 설명하는 최상위 메시지 |
| Section h2 | 작업 블록의 의미 |
| Eyebrow | 섹션 분류/시스템 영역 표시 |
| Muted text | 설명, 부가 정보, 빈 상태 |
| Badge text | 상태/메타데이터 압축 표시 |

## 7. 레이아웃 시스템

### 7.1 전체 폭

공통 container 폭:

```css
width: min(100% - 2rem, 1120px);
```

900px 이하에서는 좌우 여백이 줄어든다.

```css
width: min(100% - 1.2rem, 1120px);
```

### 7.2 Header

Header는 다음 성격이다.

- 반투명 배경: `--header-bg`
- blur 처리: `backdrop-filter: blur(10px)`
- 하단 border
- 브랜드와 nav를 flex로 배치
- 모바일에서는 grid로 바뀌며 nav가 2열 또는 1열 버튼 배열이 된다.

Header는 sticky는 아니지만, 페이지 최상단에서 명확한 진입점과 권한별 메뉴를 제공한다.

### 7.3 Card surfaces

다음 컴포넌트는 같은 표면 규칙을 공유한다.

```css
.hero,
.page-section,
.info-card,
.stat-card,
.dashboard-list-card
```

공통 속성:

- white/strong surface
- 1px border
- 1.25rem radius
- soft shadow

이 덕분에 홈, 리스트, 상세, 로그인, 매뉴얼 화면이 같은 디자인 언어로 묶인다.

### 7.4 Grid

주요 grid:

- `info-grid`: auto-fit, min 220px
- `stats-grid`: auto-fit, min 220px
- `filter-grid`: desktop 4 columns
- `detail-layout`: 2fr / minmax(320px, 1fr)
- `meta-grid`: 2 columns
- `manual-layout`: 300px sidebar + content

운영 화면의 정보 밀도는 높지만, grid 단위가 명확해 사용자는 화면 구조를 예측할 수 있다.

## 8. 컴포넌트 설계

### 8.1 Button

기본 버튼:

- pill 형태
- min-height 2.9rem
- teal background
- white text
- bold

Secondary 버튼:

- white surface
- border
- link color

Compact 버튼:

- 테이블 action에 사용
- min-height 2.4rem

UX 평가:

- 기본 CTA와 보조 액션 구분이 명확하다.
- pill radius는 운영 도구치고 부드럽지만, 전체 디자인의 따뜻한 톤과 일관된다.
- 위험 액션 전용 버튼 스타일은 현재 주요 화면에서는 두드러지지 않는다. 삭제/위험 작업이 늘어나면 danger 버튼 토큰을 별도로 정의하는 것이 좋다.

### 8.2 Status pill

상태 배지는 운영 화면의 핵심 컴포넌트다.

장점:

- 테이블과 상세 화면 모두에서 재사용
- 텍스트와 색상 병행
- 상태 종류별 의미가 명확함

주의:

- 상태명이 모두 영문 uppercase라 빠른 개발/운영에는 좋지만, 비기술 운영자에게는 한국어 라벨 병기가 더 친절할 수 있다.

### 8.3 Stat card

KPI 카드 구조:

- eyebrow
- 큰 숫자
- label
- note

사용 목적:

- 전체 제품 수
- 스마트라벨 수
- 누적 인식 건수
- 검토 필요 건수

UX 평가:

- 첫 화면에서 운영 우선순위를 빠르게 파악하게 한다.
- `Needs Review`는 warning tone으로 차별화되어 스캔성이 좋다.

### 8.4 Data table

데스크톱:

- wide table
- horizontal scroll 가능
- hover row highlight
- uppercase table header

모바일:

- `thead` 숨김
- 각 row를 카드로 변환
- `td::before { content: attr(data-label); }`로 label 표시

UX 평가:

- 모바일에서도 표 데이터를 잃지 않는 구현이 좋다.
- Device ID처럼 긴 문자열은 카드에서 길어질 수 있으므로 copy 버튼 또는 축약 표시가 있으면 운영 효율이 개선된다.

### 8.5 Form

Form field:

- min-height 2.9rem
- radius 0.9rem
- label bold
- error는 `field-error`

상세 화면의 수동 보정 form은 sticky aside에 있어, 긴 상세 데이터를 보면서도 액션 위치를 잃지 않는다.

### 8.6 Empty state

빈 상태는 dashed border와 muted text를 사용한다.

장점:

- 에러와 빈 목록을 시각적으로 구분
- 다음 행동 안내가 포함됨

## 9. 화면별 UX 분석

### 9.1 Home

목적:

- 시스템이 무엇인지 설명
- 이력 화면으로 진입
- 주요 KPI와 최근 이력을 요약

강점:

- Hero copy가 운영자 관점으로 명확하다.
- Feature cards가 시스템 기능을 4개로 압축한다.
- KPI와 Recent Activity가 바로 이어져 실제 운영 상태를 보여준다.

개선 제안:

- 비로그인 상태에서 `Recognition History` nav는 로그인으로 이동하지만, 홈 CTA는 `/dashboard/history/`로 직접 연결되어 로그인 리다이렉트가 발생한다. 의도는 맞지만 CTA label 옆에 “스태프 로그인 필요” 표시가 있으면 기대가 더 명확하다.
- Recent Activity의 `Device` 값은 UUID 전체가 노출되어 화면 밀도를 높인다. 중간 축약 또는 monospace/copy affordance를 고려할 수 있다.

### 9.2 Recognition History

목적:

- 운영자가 검토 대상 인식 이력을 찾는다.

강점:

- 필터 조건이 Status/Product/Device로 실무적이다.
- 테이블 컬럼이 운영 판단에 필요한 데이터 중심이다.
- 썸네일, 상태, confidence, 기기 정보가 한 줄에 모여 있다.

개선 제안:

- `LOW_CONFIDENCE`, `ERROR`, `NOT_FOUND` 같은 검토 필요 상태를 기본 quick filter로 제공하면 반복 작업이 줄어든다.
- 테이블이 매우 넓으므로 데스크톱에서도 sticky first column 또는 sticky action column이 있으면 대량 검토에 유리하다.
- 페이지네이션 또는 무한 스크롤 여부를 명확히 확인해야 한다. 이력이 증가하면 필수다.

### 9.3 Recognition Detail

목적:

- 단일 인식 건을 근거 중심으로 검토하고 수동 보정한다.

강점:

- 이미지, 인식 요약, 제품, 스마트라벨, raw JSON 순서가 논리적이다.
- 수동 보정 form이 sticky aside로 고정되어 작업 효율이 높다.
- `raw_recognition_result`를 JSON 박스로 보여줘 디버깅에 유리하다.

개선 제안:

- 수동 보정 저장 전후의 변경 이력이 별도 timeline으로 보이면 감사 추적성이 올라간다.
- 이미지 확대/원본 열기 기능이 있으면 라벨 판독과 오인식 검토에 도움이 된다.
- 상세 화면에서 다음/이전 검토 대상 이동 버튼을 추가하면 반복 검수 흐름이 좋아진다.

### 9.4 Manual

목적:

- 내부 문서와 OpenAPI/YAML을 탐색한다.
- staff에게 APK 다운로드를 제공한다.

강점:

- 단계 선택, 파일 선택, 검색이 함께 있어 진입 경로가 다양하다.
- 좌측 문서 트리와 우측 뷰어 구조가 문서 브라우저로 적합하다.
- OpenAPI 문서의 metadata를 별도 카드로 요약하는 점이 좋다.

개선 제안:

- 모바일에서 문서 트리 hide/show 상태가 localStorage에 유지되면 반복 사용성이 좋아진다.
- 검색 결과 카드에 match count나 파일 수정일이 있으면 운영자가 최신 문서를 찾기 쉽다.

### 9.5 Login

목적:

- 운영 화면 접근 권한 확인

강점:

- 간결한 단일 카드 구조
- 오류 영역이 명확함
- next hidden field 지원

개선 제안:

- 운영자용 계정임을 더 분명히 하기 위해 “스태프 계정 전용” 안내를 보강할 수 있다.

## 10. 반응형 UX

주요 breakpoint:

- 960px: 상세 2단 레이아웃을 1단으로 전환
- 900px: container 여백 축소
- 760px: header/nav 재배치, 테이블 카드화
- 640px: button row 세로 배치, filter/meta grid 1열화
- 520px: nav 1열

반응형 전략은 좋은 편이다.

특히 테이블 모바일 변환은 운영 데이터 화면에서 중요하다. `td[data-label]`를 이용해 table semantics를 시각 카드로 변환하는 방식은 구현 비용 대비 효과가 크다.

다만 실제 운영자가 모바일로 이력 검토를 많이 한다면, 일부 컬럼은 기본 접기/펼치기 구조로 줄이는 편이 좋다.

## 11. 접근성

이미 구현된 접근성 요소:

- `lang="ko"`
- skip link
- `main#main-content`와 `tabindex="-1"`
- nav `aria-label`
- theme toggle `role="group"`, `aria-pressed`, `aria-label`
- 이미지 alt
- focus-visible outline
- breadcrumb `aria-current`
- form label 연결

개선 제안:

- 상태 배지는 색상 의존을 줄이기 위해 이미 텍스트가 있으므로 적절하다.
- theme toggle swatch는 시각적으로 작다. 터치 target은 버튼 1.125rem으로 작으므로 모바일 접근성 기준에서는 44px 권장 크기에 못 미친다. Header에서 더 큰 hit area를 제공하는 것이 좋다.
- 테이블 모바일 카드화 시 DOM은 여전히 table이므로 스크린리더 경험은 확인이 필요하다.

## 12. 보안/권한 UX

확인된 권한 흐름:

- `/dashboard/history/`: staff required
- `/dashboard/history/<id>/`: staff required
- `/manual/`: 로그인 필요, staff이면 APK panel 표시
- Swagger/Admin: superuser 조건으로 nav 노출
- 비로그인 상태 nav에서는 manual/history가 login next 흐름으로 연결됨

UX상 권한이 필요한 메뉴를 숨기기보다 로그인으로 유도한다. 내부 운영 서비스에서는 적절한 선택이다.

## 13. `petlens` 보조 디자인 분석

`petlens`는 `web-api`와 다른 디자인 계열이다.

주요 특징:

- Bootstrap 5 CDN 사용
- 고정 좌측 sidebar 260px
- sticky top header
- primary blue `#2563eb`
- 배경은 `#f8fafc`, panel은 white
- dashboard/kpi/pipeline 중심
- ML workflow 단계형 navigation

`web-api`가 “따뜻한 운영 콘솔”이라면 `petlens`는 “전형적인 ML Ops admin console”이다.

두 시스템의 차이:

| 항목 | web-api | petlens |
| --- | --- | --- |
| 목적 | 모바일 인식 결과 운영/보정 | 모델/데이터셋/학습 관리 |
| Navigation | top header nav | fixed left sidebar |
| Accent | teal | blue |
| 배경 | cream/warm | slate/cool |
| 카드 radius | 1.25rem | 12px |
| UX 밀도 | 중간 | 높음 |
| 주요 패턴 | table/detail/manual correction | pipeline/kpi/sidebar workflow |

장기적으로 두 시스템을 하나의 제품군으로 묶으려면 브랜드 토큰, 상태 배지, 버튼, 폼 radius, header/sidebar 정책 중 일부를 공통화하는 것이 좋다. 다만 현재는 역할이 다르므로 분리도 타당하다.

## 14. 현재 디자인 강점

1. 운영 목적이 명확하다.
   - Hero, KPI, Recent Activity가 모두 운영자 업무와 직접 연결된다.

2. 디자인 토큰이 체계적이다.
   - CSS variables로 light/dark theme을 안정적으로 관리한다.

3. 상태 가시성이 좋다.
   - `status-pill`이 테이블과 상세에서 일관되게 쓰인다.

4. 상세 검토 UX가 실무적이다.
   - 이미지/메타데이터/raw JSON/수동 보정을 한 화면에서 처리한다.

5. 반응형 대응이 충분하다.
   - 테이블 카드화와 grid 재배치가 구현되어 있다.

6. 접근성 기본기가 있다.
   - skip link, focus ring, aria 속성, label 구조가 반영되어 있다.

## 15. 주요 UX 리스크

1. 비로그인 홈의 공개 정보 범위
   - Recent Activity에 device UUID와 인식 count가 공개된다. 내부 운영 시스템이라면 공개 범위를 재검토해야 한다.

2. 검토 작업 효율
   - 대량 검수 시 quick filter, 다음/이전 이동, bulk action이 부족할 수 있다.

3. 긴 값 처리
   - Device ID, raw JSON, 제품명 등 긴 값은 copy/축약/tooltip 패턴이 필요하다.

4. Theme toggle 터치 target
   - 현재 swatch 버튼은 시각적으로 작다. 모바일 터치 접근성 기준으로 확대가 필요하다.

5. 상태 라벨의 언어
   - 운영자가 개발자가 아니라면 `LOW_CONFIDENCE`, `NOT_FOUND` 같은 영문 상태는 한국어 병기가 더 낫다.

## 16. 권장 개선안

### 16.1 우선순위 높음

1. 홈 Recent Activity 공개 범위 검토
   - 비로그인 사용자에게 device ID 전체 노출을 막거나, masked value로 표시한다.

2. History quick filters 추가
   - `검토 필요`, `오류`, `저신뢰도`, `오늘 업로드` 같은 바로가기 필터를 추가한다.

3. Detail next/previous navigation
   - 검토 대상 리스트에서 다음 건으로 이동할 수 있게 한다.

4. 이미지 확대/원본 보기
   - 상세 화면 이미지 프레임에 “원본 열기” 또는 modal zoom을 제공한다.

### 16.2 우선순위 중간

1. Device ID copy button
   - 긴 device ID를 클릭 한 번으로 복사하게 한다.

2. 상태 한국어 병기
   - 예: `LOW_CONFIDENCE · 낮은 신뢰도`

3. Manual sidebar 상태 저장
   - hide/show 상태를 localStorage에 저장한다.

4. Theme toggle hit area 확대
   - 버튼 영역을 최소 36px 이상으로 확장한다.

### 16.3 우선순위 낮음

1. `petlens`와 `web-api` 디자인 토큰 일부 통합
   - status badge, button, card radius 정도부터 맞춘다.

2. Dashboard mini chart
   - 최근 7일 인식 건수와 오류율을 작은 sparkline으로 보여준다.

3. Audit timeline
   - 수동 보정 기록을 상세 화면에 timeline으로 표시한다.

## 17. 구현 가이드라인

앞으로 화면을 추가할 때 다음 규칙을 유지한다.

1. 페이지 최상단에는 `section-heading`을 둔다.
2. 운영 액션은 `.button`, 보조 액션은 `.button-secondary`를 쓴다.
3. 상태는 반드시 `status_badge.html` include를 재사용한다.
4. 표는 `data-label`을 모든 `td`에 넣어 모바일 카드화를 유지한다.
5. 카드형 컨테이너는 `.page-section` 또는 기존 surface token을 재사용한다.
6. 새 색상은 직접 hardcode하지 말고 `base.css` token으로 추가한다.
7. staff/superuser 권한에 따라 nav 노출을 분리한다.
8. 장시간 운영 화면이므로 dark theme 호환을 반드시 확인한다.
9. 이미지 중심 화면은 원본 확인, 확대, 다운로드 중 최소 하나를 제공한다.
10. 필터 화면은 초기화 action을 항상 제공한다.

## 18. 파일 참조

주요 파일:

- `web-api/templates/base.html`
- `web-api/templates/home.html`
- `web-api/templates/includes/nav.html`
- `web-api/templates/includes/status_badge.html`
- `web-api/templates/includes/stat_card.html`
- `web-api/templates/recognition/history_list.html`
- `web-api/templates/recognition/history_detail.html`
- `web-api/templates/manual/manual.html`
- `web-api/templates/registration/login.html`
- `web-api/static/css/base.css`
- `web-api/static/css/dashboard.css`
- `web-api/static/css/manual.css`
- `web-api/static/js/theme.js`
- `petlens/templates/base.html`
- `petlens/static/css/petlens.css`

배포 확인:

- `https://pet.thesysm.com/`: 200 OK
- `https://pet.thesysm.com/dashboard/history/`: 비로그인 상태에서 login next 흐름 확인
- `https://pet.thesysm.com/login/`: 200 OK

## 19. theTreasure 적용 내역

2026-06-04 기준으로 thePET `web-api` 화면 설계를 theTreasure Host Web에 다음 범위로 반영했다.

### 19.1 기본/다크 모드

theTreasure 공통 레이아웃은 thePET와 동일한 방식으로 `html[data-theme]` 기반 테마를 사용한다.

- 초기값: `data-theme="default"`
- 저장소: `localStorage.theme`
- 지원값: `default`, `dark`
- 적용 스크립트: `static/js/theme.js`
- 초기 깜빡임 방지: `templates/base.html`의 head에서 저장된 theme을 먼저 적용

Header 브랜드 옆에는 thePET와 같은 원형 swatch 토글을 둔다.

```text
기본 배경 버튼
다크 배경 버튼
aria-pressed 상태 동기화
```

색상 토큰도 thePET `web-api/static/css/base.css`의 값을 기준으로 맞춘다.

주요 light token:

| 토큰 | 값 |
| --- | --- |
| `--bg` | `#f7f1e3` |
| `--bg-top` | `rgba(255, 255, 255, 0.82)` |
| `--surface` | `#fffaf3` |
| `--surface-strong` | `#ffffff` |
| `--surface-muted` | `#f4ead8` |
| `--border` | `#ded4c6` |
| `--text` | `#1d2430` |
| `--link` | `#115e59` |
| `--accent` | `#0f766e` |
| `--header-bg` | `rgba(255, 253, 248, 0.92)` |

주요 dark token:

| 토큰 | 값 |
| --- | --- |
| `--bg` | `#111827` |
| `--bg-top` | `rgba(30, 41, 59, 0.5)` |
| `--surface` | `#172033` |
| `--surface-strong` | `#1f2937` |
| `--surface-muted` | `#223045` |
| `--border` | `#374151` |
| `--text` | `#f9fafb` |
| `--link` | `#93c5fd` |
| `--accent` | `#14b8a6` |
| `--header-bg` | `rgba(17, 24, 39, 0.92)` |

Bootstrap navbar의 hamburger icon은 dark mode에서 배경과 섞이지 않도록 별도 밝기 필터를 적용한다.

### 19.2 Manual 화면

theTreasure는 `/manual/` 경로에 로그인 필요 매뉴얼 화면을 제공한다.

문서 원본 위치:

```text
/home/cskang/ganzskang/theTreasure/docs/*
```

Manual 화면 구성:

1. 상단 hero와 문서/분류 통계
2. 문서 분류 select
3. 문서 select
4. 문서 내용 검색 input
5. 좌측 문서 목록 sidebar
6. 우측 문서 viewer
7. 원문 보기 링크
8. sidebar 접기/펼치기 상태 저장

문서 탐색 정책:

- `docs/` 디렉터리 밖 파일은 열 수 없다.
- 지원 확장자는 `.md`, `.txt`, `.yml`, `.yaml`이다.
- `00_`, `01_` 같은 숫자 prefix를 문서 분류로 사용한다.
- 문서 경로는 Django path converter로 받되 service layer에서 정규화/검증한다.
- 커스텀 template tag에 의존하지 않고 view context에서 렌더링 가능한 목록을 전달한다.

### 19.3 적용 파일

theTreasure 반영 파일:

- `templates/base.html`
- `static/css/thetreasure.css`
- `static/js/theme.js`
- `static/js/manual-controls.js`
- `games/manual_services.py`
- `games/manual_views.py`
- `games/manual_urls.py`
- `templates/manual/manual.html`
- `config/urls.py`

### 19.4 접근성

반영된 접근성 규칙:

- `lang="ko"`
- skip link
- `main#main-content`
- theme toggle `role="group"` / `aria-label` / `aria-pressed`
- manual sidebar toggle `aria-expanded`
- focus-visible outline
- dark mode navbar hamburger 가시성 보장

## 20. 결론

thePET `web-api`의 현재 웹디자인은 내부 운영자가 인식 이력과 스마트라벨 데이터를 안전하게 검토하는 데 적합한 구조다. 따뜻한 cream 배경과 teal accent, 카드형 KPI, 상태 배지, responsive table, sticky correction panel이 결합되어 업무 흐름이 명확하다.

가장 먼저 개선할 부분은 새 기능 추가가 아니라 운영 효율과 정보 보호다. 특히 공개 홈의 Recent Activity 노출 범위, 검토 필요 quick filter, 상세 화면 다음/이전 이동, 이미지 확대 기능을 추가하면 현재 디자인 체계를 유지하면서 실사용성이 크게 좋아진다.

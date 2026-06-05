# 27. Codex Treasure UX Screen Flow Test Prompt - Unified

## Codex 실행 프롬프트

```text
너는 현재 `theTreasure` 프로젝트의 UX 구현 결과를 실제 화면 흐름 기준으로 검수하는 Codex 검수 담당자이다.

현재 작업 위치는 Django root directory인 `theTreasure/`이다.

먼저 아래 문서를 읽어라.

- ./docs/25_treasure_ux_design_spec.md
- ./docs/26_codex_treasure_ux_implementation_prompt.md
- ./docs/23_jigsaw_unlock_board_design.md
- ./docs/24_codex_jigsaw_unlock_board_prompt.md

검수 목표:
Django Host 웹과 Android Explorer/Audience 앱이 통합 UX 설계서에 맞게 구현되었고, 실제 사용자 흐름이 깨지지 않는지 확인한다.

1. 서버 준비

cd /home/cskang/ganzskang/theTreasure
python3 manage.py check
python3 manage.py migrate
python3 manage.py create_demo_data
python3 manage.py runserver 0.0.0.0:8000

2. Django Web 공통 UX 검수

확인:
- html[data-theme] 적용 여부
- default/dark theme toggle
- localStorage.theme
- theme toggle aria-pressed
- skip link
- main#main-content
- Header/Nav/Footer
- dark mode navbar hamburger 가시성
- status badge 한국어 병기
- 버튼 색상과 hit area
- table data-label
- form label
- image alt
- empty state

3. Django Web 화면 검수

대상:
- Home
- Login
- Signup
- Manual
- Host Dashboard
- My Games
- Game Create
- Game Detail / Manage
- Jigsaw Hint Library
- Jigsaw Hint Create
- Jigsaw Hint Detail
- Hint Response
- Certificates
- Swagger link
- Admin link

각 화면 확인:
- 따뜻한 운영 콘솔 톤
- 카드/테이블/폼 일관성
- 배경/글자 대비
- primary/secondary/danger/treasure 버튼 구분
- 상태 배지
- 모바일 반응형
- 빈 상태

4. Manual 화면 검수

- /manual/ 로그인 필요 여부
- docs 문서 목록 표시
- 분류 select
- 문서 select
- 검색 input
- sidebar 접기/펼치기
- localStorage 상태 저장
- 원문 보기 링크
- docs 밖 파일 접근 차단
- .md/.txt/.yml/.yaml 지원

5. Host 기능 흐름 검수

- host1/password 로그인
- 직소퍼즐 힌트 생성
- 4x4 조각 생성
- 조각 선택/확정
- 게임 생성
- 첫 번째 힌트로 직소퍼즐 힌트 선택
- 게임 공표
- explorer1 참가 신청
- Host 참가 승인
- 게임 시작
- FIRST_HINT unlock 확인
- 추가 힌트 요청 확인
- 추가 힌트 응답에서 조각 1개 선택
- EXTRA_HINT unlock 확인
- 발견 신고 승인
- 인증서 사용 완료

6. API 검수

- POST /api/auth/login/
- GET /api/games/
- GET /api/games/{game_id}/
- POST /api/games/{game_id}/join/
- GET /api/games/{game_id}/hints/
- GET /api/games/{game_id}/jigsaw-board/
- POST /api/games/{game_id}/hint-requests/
- POST /api/games/{game_id}/claims/
- GET /api/certificates/
- GET /api/games/{game_id}/audience/status/
- GET /api/games/{game_id}/audience/events/

확인:
- jigsaw-board 공개 조각만 image_url
- 잠긴 조각 image_url null
- unlocked_count 증가

7. Android 빌드/설치

cd /home/cskang/ganzskang/theTreasure/mobile
./gradlew assembleDebug

adb devices
adb install -r /home/cskang/ganzskang/theTreasure/mobile/app/build/outputs/apk/debug/app-debug.apk
adb shell monkey -p com.thetreasure.app -c android.intent.category.LAUNCHER 1

8. Android 화면 검수

대상:
- LoginScreen
- GameBoardScreen
- GameDetailScreen
- HintListScreen
- Jigsaw Board Section
- HintRequestScreen
- TreasureClaimScreen
- AudienceStatusScreen
- AudienceEventsScreen
- MyCertificatesScreen
- CertificateDetailScreen

확인:
- crash 없음
- theme 적용
- status badge
- game card
- jigsaw board
- 공개 조각 이미지
- 잠긴 조각 회색 박스 + 자물쇠
- contentDescription
- 일반 힌트 목록 유지
- loading/error/empty state

9. Logcat 확인

adb logcat -d | grep -i -E "thetreasure|treasure|retrofit|okhttp|http|exception|error|fatal|crash" | tail -200

10. 최종 검증

cd /home/cskang/ganzskang/theTreasure
python3 manage.py check
python3 manage.py test
python3 manage.py spectacular --file schema.yml
python3 manage.py makemigrations --check --dry-run
cd mobile
./gradlew assembleDebug

11. 문제가 있으면
- UX 설계 범위 안에서 최소 수정
- 기능을 새로 늘리지 말 것
- 수정 후 검증 명령 재실행

12. 최종 보고 형식

[theTreasure UX 통합 화면 흐름 검수 결과]

1. 공통 Theme/Layout
- 결과:
- 문제:
- 수정:

2. Manual
- 결과:
- 문제:
- 수정:

3. Host Dashboard/My Games/Game Detail
- 결과:
- 문제:
- 수정:

4. Jigsaw UX
- 결과:
- 문제:
- 수정:

5. Hint Response/Unlock UX
- 결과:
- 문제:
- 수정:

6. Certificate UX
- 결과:
- 문제:
- 수정:

7. API 검수
- 결과:
- 문제:
- 수정:

8. Android UX
- 결과:
- 문제:
- 수정:

9. Android Jigsaw Board
- 공개 조각:
- 잠긴 조각:
- 문제:
- 수정:

10. 접근성/반응형
- 결과:
- 문제:
- 수정:

11. 최종 검증
- check:
- test:
- spectacular:
- makemigrations --check:
- assembleDebug:

12. 남은 리스크
- 항목:
```

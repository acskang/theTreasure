# 24. Codex Jigsaw Unlock Board Prompt

> Project: 보물찾기 Treasure Hunt Service  
> Feature: 직소퍼즐 여러 조각 공개 + Android 퍼즐판 UI  
> Current Directory: `theTreasure/`  
> Docs Location: `./docs/*`  
> Backend: Django + DRF  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  

## Codex 실행 프롬프트

```text
너는 현재 `theTreasure` 프로젝트에서 직소퍼즐 힌트 확장 기능을 구현하는 Codex 개발자이다.

현재 작업 위치는 Django root directory인 `theTreasure/`이다.

먼저 아래 문서를 반드시 읽고 요구사항을 이해하라.

- ./docs/23_jigsaw_unlock_board_design.md
- ./docs/21_jigsaw_hint_design.md
- ./docs/22_codex_jigsaw_hint_prompt.md
- ./docs/04_backend_design.md
- ./docs/05_database_design.md
- ./docs/06_api_design.md
- ./docs/07_android_app_design.md
- ./docs/09_android_screen_design.md
- ./docs/10_security_privacy_design.md

이번 작업의 목표:
기존 직소퍼즐 힌트 만들기 기능을 확장하여, Explorer 개인별 공개 조각을 서버에서 관리하고, Android 앱의 기존 힌트 목록 화면 안에 직소퍼즐 퍼즐판 UI를 추가한다.

핵심 정책:
1. 공개 조각은 Explorer 개인별로 관리한다.
2. 첫 번째 공개 조각은 Host가 JigsawHintTemplate에서 선택한 selected_piece 1개이다.
3. Host가 게임 시작 버튼을 누르면 Game은 ANNOUNCED에서 IN_PROGRESS로 바뀐다.
4. 게임 시작 시 첫 번째 힌트가 PUBLISHED 되고, 확정된 Explorer 전체에게 FIRST_HINT 조각 Unlock이 생성된다.
5. 게임 시작 후에는 새로운 참가 신청/승인을 허용하지 않는다.
6. 추가 힌트 응답 시 Host는 조각 1개를 선택해 요청한 Explorer에게만 EXTRA_HINT로 공개한다.
7. Android 힌트 목록 화면에는 직소퍼즐 힌트판 섹션을 추가한다.
8. 공개된 조각은 실제 이미지로 표시하고, 잠긴 조각은 회색 박스 + 자물쇠 아이콘으로 표시한다.

중요:
- 기존 MVP 1차 기능을 깨뜨리지 마라.
- 기존 직접 이미지 업로드 방식과 기존 힌트 목록 API는 유지한다.
- Android Host 기능은 추가하지 마라.
- GPS, WebSocket, QR, 실제 직소퍼즐 모양, 퀘스트 자동 검증은 구현하지 마라.
- 이번 작업은 여러 조각 공개 + Android 퍼즐판 UI에 집중한다.

백엔드 구현 사항:

1. JigsawPieceUnlock 모델 추가

필드:
- game: FK Game
- participation: FK GameParticipation
- template: FK JigsawHintTemplate
- piece: FK JigsawHintPiece
- unlocked_by: FK User nullable
- unlock_reason: FIRST_HINT, EXTRA_HINT, MANUAL, SYSTEM
- source_hint: FK Hint nullable
- source_hint_request: FK HintRequest nullable
- unlocked_at: DateTimeField
- created_at: DateTimeField

제약:
- unique(game, participation, piece)

2. Hint 모델에 jigsaw_template nullable FK 추가

목적:
- 어떤 Hint가 어떤 JigsawHintTemplate에서 만들어졌는지 추적
- 게임의 퍼즐판 API에서 템플릿을 찾기 위함

주의:
- 기존 Hint.image 동작은 유지한다.
- 직접 이미지 업로드 힌트는 jigsaw_template이 null이어도 된다.

3. 서비스 함수 추가

가능하면 `games/jigsaw_unlock_services.py`를 만든다.

구현 함수:
- get_game_jigsaw_template(game)
- unlock_first_jigsaw_piece_for_game(game, actor)
- unlock_piece_for_participation(game, participation, piece, actor, reason, source_hint=None, source_hint_request=None)
- get_jigsaw_board_for_participation(game, participation, request=None)
- start_game(game, actor)

4. 게임 시작 서비스 함수

start_game 요구사항:
- game.status == ANNOUNCED 인 경우만 허용
- APPROVED participation이 1명 이상 있어야 한다.
- 첫 번째 힌트가 있어야 한다.
- 첫 번째 힌트를 PUBLISHED 처리한다.
- game.status = IN_PROGRESS
- game.started_at 설정
- 직소퍼즐 템플릿이 연결되어 있으면 FIRST_HINT unlock 생성
- 이벤트 로그 기록
- transaction.atomic 사용 권장

5. 참가 신청/승인 정책 변경

- join_game은 game.status == ANNOUNCED 일 때만 허용한다.
- approve_participation은 game.status == ANNOUNCED 일 때만 허용한다.
- IN_PROGRESS 이후에는 참가 신청/승인 불가.
- 기존에 참가자 승인 시 자동으로 IN_PROGRESS로 전환되던 로직이 있다면 제거하거나 변경한다.

6. Host 웹 변경

게임 상세/관리 화면:
- game.status == ANNOUNCED
- APPROVED 참가자 수 >= 1
- 첫 번째 힌트 존재
조건이면 "게임 시작" 버튼 표시.

새 URL 예:
- /host/games/<id>/start/

게임 시작 버튼을 누르면 start_game 실행.

참가 승인/거절:
- ANNOUNCED 상태에서만 버튼 표시 또는 동작 허용.
- IN_PROGRESS 이후에는 승인/거절 불가 메시지 표시.

추가 힌트 응답 화면:
- 해당 게임에 jigsaw_template이 있으면 조각 선택 UI 추가.
- 요청자의 participation에게 아직 공개되지 않은 조각만 선택 가능.
- Host가 응답 저장 시 조각을 선택했다면 JigsawPieceUnlock을 EXTRA_HINT로 생성.
- 이미 공개된 조각은 disabled 또는 "이미 공개됨"으로 표시.

7. API 추가

새 API:
- GET /api/games/{game_id}/jigsaw-board/

권한:
- 로그인 필요
- 해당 게임의 APPROVED participation 필요
- 로그인한 Explorer 기준으로 board 반환

응답 구조:
{
  "game_id": 1,
  "template_id": 3,
  "grid_size": 4,
  "total_pieces": 16,
  "unlocked_count": 2,
  "pieces": [
    {
      "piece_id": 1,
      "row": 0,
      "col": 0,
      "piece_index": 0,
      "is_unlocked": true,
      "image_url": "http://server/media/jigsaw/pieces/piece_0.png"
    },
    {
      "piece_id": 2,
      "row": 0,
      "col": 1,
      "piece_index": 1,
      "is_unlocked": false,
      "image_url": null
    }
  ]
}

직소퍼즐이 없는 게임이면:
{
  "game_id": 1,
  "template_id": null,
  "grid_size": null,
  "total_pieces": 0,
  "unlocked_count": 0,
  "pieces": []
}

8. Swagger/OpenAPI

- 새 API /api/games/{game_id}/jigsaw-board/ 문서화
- 기존 schema 생성이 계속 통과해야 한다.

Android 구현 사항:

1. Retrofit API 추가
- GET /api/games/{game_id}/jigsaw-board/

2. 데이터 모델 추가
- JigsawBoardResponse
- JigsawBoardPiece

필드:
- game_id
- template_id nullable
- grid_size nullable
- total_pieces
- unlocked_count
- pieces
- piece_id
- row
- col
- piece_index
- is_unlocked
- image_url nullable

3. Repository/ViewModel 수정
- HintListScreen 진입 시 기존 hints API와 jigsaw-board API를 함께 호출한다.
- jigsaw-board API 실패 시 전체 화면을 죽이지 말고 퍼즐판 섹션만 에러 또는 숨김 처리한다.

4. HintListScreen UI 수정
- 기존 힌트 목록 위에 "직소퍼즐 힌트판" 섹션 추가
- pieces가 비어 있으면 섹션 숨김
- grid_size 기준으로 정사각형 grid 표시
- 공개된 조각은 image_url 이미지 표시
- 잠긴 조각은 회색 Box + Lock 아이콘 표시
- unlocked_count / total_pieces 표시

5. 이미지 로딩
- 기존 프로젝트가 Coil을 쓰고 있으면 Coil 사용
- 없으면 Compose에서 사용 가능한 기존 이미지 로딩 방식 사용
- 새 라이브러리 추가가 필요하면 Gradle에 최소 변경으로 추가

테스트:

Backend 테스트:
1. JigsawPieceUnlock 모델 생성 테스트
2. unique(game, participation, piece) 중복 방지 테스트
3. start_game 시 ANNOUNCED → IN_PROGRESS 전환 테스트
4. start_game 시 FIRST_HINT unlock 생성 테스트
5. start_game 후 참가 신청 불가 테스트
6. start_game 후 참가 승인 불가 테스트
7. 추가 힌트 응답 시 EXTRA_HINT unlock 생성 테스트
8. jigsaw-board API에서 공개 조각만 image_url 제공 테스트
9. 잠긴 조각은 image_url null 테스트
10. 직소퍼즐 없는 게임은 빈 board 반환 테스트

Android 검증:
- ./gradlew assembleDebug 통과
- 가능하면 앱 실행 후 힌트 목록 화면에서 퍼즐판 섹션 확인

검증 명령:
Backend:
- python3 manage.py check
- python3 manage.py makemigrations
- python3 manage.py migrate
- python3 manage.py test
- python3 manage.py spectacular --file schema.yml

Android:
- cd mobile
- ./gradlew assembleDebug

최종 보고 형식:

[직소퍼즐 여러 조각 공개 + Android 퍼즐판 UI 구현 결과]

1. 구현 요약
- 내용:

2. 백엔드 모델/마이그레이션
- 추가/수정 모델:
- migration:

3. 상태 전이 변경
- 게임 시작 버튼:
- ANNOUNCED 참가 신청/승인 제한:
- IN_PROGRESS 이후 제한:

4. Host 웹 변경
- URL:
- 화면/버튼:
- 추가 힌트 응답 조각 선택:

5. API 변경
- 새 API:
- 응답 구조:
- Swagger:

6. Android 변경
- 추가 모델:
- API:
- 화면:
- 빌드:

7. 테스트/검증
- python3 manage.py check:
- makemigrations/migrate:
- python3 manage.py test:
- spectacular:
- assembleDebug:

8. 변경 파일
- 파일 목록:

9. 남은 리스크/확장 과제
- 항목:
```

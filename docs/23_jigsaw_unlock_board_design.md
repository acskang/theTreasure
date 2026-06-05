# 23. Jigsaw Unlock Board Design

> Project: 보물찾기 Treasure Hunt Service  
> Feature: 직소퍼즐 여러 조각 공개 + Android 퍼즐판 UI  
> Backend: Django + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Existing App: `games`  
> Depends on: `21_jigsaw_hint_design.md`, `22_codex_jigsaw_hint_prompt.md`

## 1. 기능 개요

이번 확장 기능은 기존 직소퍼즐 힌트 만들기 기능을 실제 게임 진행에 연결한다.

추가 목표:

```text
1. Host가 선택한 첫 번째 조각을 게임 시작 시 확정 Explorer 전체에게 공개한다.
2. Explorer별로 공개된 퍼즐 조각을 서버 DB에서 관리한다.
3. 추가 힌트 응답 시 Host가 조각 1개를 선택해 요청한 Explorer에게만 추가 공개한다.
4. Android 앱의 기존 힌트 목록 화면 안에 직소퍼즐 퍼즐판 UI를 추가한다.
5. 공개된 조각은 실제 이미지로 표시하고, 잠긴 조각은 회색 박스 + 자물쇠 아이콘으로 표시한다.
```

## 2. 핵심 정책

### 2.1 공개 조각은 Explorer 개인별 관리

같은 게임에 참가한 Explorer라도 볼 수 있는 퍼즐 조각이 다를 수 있다.

| Explorer | 공개 조각 예시 |
|---|---|
| explorer1 | 1번, 5번, 8번 |
| explorer2 | 1번 |
| explorer3 | 1번, 3번 |

### 2.2 첫 번째 공개 조각

첫 번째 공개 조각은 기존 `JigsawHintTemplate.selected_piece` 1개를 사용한다.

| 상황 | 공개 대상 | 공개 조각 |
|---|---|---|
| 게임 시작 | 확정된 Explorer 전체 | Host가 선택한 selected_piece 1개 |

### 2.3 추가 공개 조각

Explorer가 추가 힌트를 요청하면 Host는 응답 화면에서 조각 1개를 추가로 선택할 수 있다.

| 상황 | 공개 대상 | 공개 조각 |
|---|---|---|
| 추가 힌트 응답 | 요청한 Explorer 개인 | Host가 선택한 조각 1개 |

### 2.4 게임 시작 후 추가 참가 불가

참가 신청과 참가 승인은 `ANNOUNCED` 상태에서만 가능하다.

| Game 상태 | 참가 신청 | Host 승인 |
|---|---:|---:|
| DRAFT | 불가 | 불가 |
| ANNOUNCED | 가능 | 가능 |
| IN_PROGRESS | 불가 | 불가 |
| COMPLETED | 불가 | 불가 |
| CANCELLED | 불가 | 불가 |

### 2.5 Host 게임 시작 버튼

Host가 명시적으로 `게임 시작` 버튼을 눌러야 `ANNOUNCED → IN_PROGRESS`가 된다.

```text
DRAFT
↓ Host 게임 공표
ANNOUNCED
↓ Host 게임 시작
IN_PROGRESS
↓ 발견 승인 또는 Host 수동 종료
COMPLETED
```

게임 시작 시 처리:

```text
1. Game 상태 ANNOUNCED → IN_PROGRESS
2. 첫 번째 힌트 PUBLISHED 처리
3. 확정된 Explorer 전체에게 FIRST_HINT JigsawPieceUnlock 생성
4. 이벤트 로그 기록
```

## 3. 추가 모델: JigsawPieceUnlock

`JigsawPieceUnlock`은 특정 게임의 특정 Explorer 참가자에게 어떤 퍼즐 조각이 공개되었는지 저장하는 모델이다.

| 필드 | 타입 | 설명 |
|---|---|---|
| game | FK Game | 게임 |
| participation | FK GameParticipation | 조각을 볼 수 있는 Explorer 참가 정보 |
| template | FK JigsawHintTemplate | 직소퍼즐 템플릿 |
| piece | FK JigsawHintPiece | 공개된 조각 |
| unlocked_by | FK User nullable | 공개 처리한 Host 또는 시스템 |
| unlock_reason | CharField choices | FIRST_HINT, EXTRA_HINT, MANUAL, SYSTEM |
| source_hint | FK Hint nullable | 연결된 Hint |
| source_hint_request | FK HintRequest nullable | 추가 힌트 요청에서 공개된 경우 연결 |
| unlocked_at | DateTimeField | 공개 시각 |
| created_at | DateTimeField | 생성 시각 |

공개 사유:

| 값 | 의미 |
|---|---|
| FIRST_HINT | 첫 번째 힌트로 공개된 조각 |
| EXTRA_HINT | 추가 힌트 응답으로 공개된 조각 |
| MANUAL | Host가 수동으로 공개한 조각 |
| SYSTEM | 향후 시스템 자동 공개용 |

제약:

```text
unique(game, participation, piece)
```

## 4. 기존 모델 변경

### 4.1 Hint.jigsaw_template 추가

게임이 어떤 `JigsawHintTemplate`을 첫 번째 힌트로 사용했는지 추적하기 위해 `Hint` 모델에 nullable FK를 추가한다.

```text
jigsaw_template = FK JigsawHintTemplate, null=True, blank=True
```

직접 이미지 업로드 힌트는 `jigsaw_template = null`이어도 된다.

### 4.2 HintRequest와 추가 조각 연결

추가 힌트 응답 시 Host가 조각 1개를 선택하면:

```text
1. 개인 Hint 생성
2. HintRequest.response_hint 연결
3. 요청자의 participation에 대해 JigsawPieceUnlock 생성
4. unlock_reason=EXTRA_HINT
5. source_hint_request=해당 HintRequest
6. source_hint=응답 Hint
```

## 5. 서비스 함수 설계

추천 파일:

```text
games/jigsaw_unlock_services.py
```

추천 함수:

```python
get_game_jigsaw_template(game)
unlock_first_jigsaw_piece_for_game(game, actor)
unlock_piece_for_participation(game, participation, piece, actor, reason, source_hint=None, source_hint_request=None)
get_jigsaw_board_for_participation(game, participation, request=None)
start_game(game, actor)
```

### start_game

처리 내용:

```text
1. game.status == ANNOUNCED 확인
2. APPROVED participation 1명 이상 확인
3. 첫 번째 힌트 존재 확인
4. 첫 번째 힌트 PUBLISHED 처리
5. game.status=IN_PROGRESS
6. game.started_at 설정
7. 직소퍼즐 템플릿이 있으면 FIRST_HINT unlock 생성
8. 이벤트 로그 기록
```

## 6. Host 웹 변경

### 6.1 게임 상세/관리 화면

게임이 `ANNOUNCED` 상태이고 승인 참가자가 1명 이상이며 첫 번째 힌트가 있으면 `게임 시작` 버튼을 표시한다.

새 URL 예:

```text
/host/games/<id>/start/
```

### 6.2 참가 승인 제한

Host는 `ANNOUNCED` 상태에서만 참가 승인/거절을 할 수 있다. `IN_PROGRESS` 이후에는 승인/거절 버튼을 숨기거나 비활성화한다.

### 6.3 추가 힌트 응답 화면

기존 추가 힌트 응답 화면에 `추가 공개할 퍼즐 조각` 선택 영역을 추가한다.

조건:

```text
해당 게임에 jigsaw_template 있음
요청자의 participation이 있음
아직 해당 Explorer에게 공개되지 않은 조각이 있음
```

UI:

```text
조각 격자판 표시
이미 공개된 조각은 disabled 또는 "이미 공개됨" 표시
잠긴 조각 중 하나 선택 가능
```

## 7. API 설계

새 API:

```text
GET /api/games/{game_id}/jigsaw-board/
```

권한:

```text
로그인 필요
해당 게임의 APPROVED participation 필요
Audience 접근 불가
```

응답 예시:

```json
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
```

직소퍼즐이 없는 게임:

```json
{
  "game_id": 1,
  "template_id": null,
  "grid_size": null,
  "total_pieces": 0,
  "unlocked_count": 0,
  "pieces": []
}
```

## 8. Android 화면 설계

기존 힌트 목록 화면 안에 `직소퍼즐 힌트판` 섹션을 추가한다.

```text
[직소퍼즐 힌트판]
[일반 힌트 목록]
```

표시 정책:

| 조각 상태 | 표시 |
|---|---|
| 공개됨 | 실제 image_url 이미지 |
| 잠김 | 회색 박스 + 자물쇠 아이콘 |

API 호출:

```text
GET /api/games/{game_id}/jigsaw-board/
GET /api/games/{game_id}/hints/
```

`pieces`가 비어 있으면 직소퍼즐 섹션을 숨기는 것을 추천한다.

## 9. 테스트 설계

Backend 테스트:

```text
1. JigsawPieceUnlock 생성 테스트
2. unique(game, participation, piece) 중복 방지 테스트
3. start_game 시 ANNOUNCED → IN_PROGRESS 전환 테스트
4. start_game 시 FIRST_HINT unlock 생성 테스트
5. start_game 후 참가 신청 불가 테스트
6. start_game 후 참가 승인 불가 테스트
7. 추가 힌트 응답 시 EXTRA_HINT unlock 생성 테스트
8. jigsaw-board API에서 공개 조각만 image_url 제공 테스트
9. 잠긴 조각은 image_url null 테스트
10. 직소퍼즐 없는 게임은 빈 board 반환 테스트
```

Android 검증:

```text
1. jigsaw-board API 응답 모델 파싱
2. HintListScreen에서 퍼즐판 섹션 표시
3. 공개 조각 이미지 표시
4. 잠긴 조각 회색 박스 + 자물쇠 표시
5. pieces가 비어 있으면 섹션 숨김
```

## 10. 완료 기준

```text
1. JigsawPieceUnlock 모델 추가
2. Hint.jigsaw_template 연결 추가
3. Host 게임 시작 버튼 구현
4. 게임 시작 시 첫 번째 힌트 공개
5. 게임 시작 시 확정 Explorer 전체에게 FIRST_HINT 조각 Unlock 생성
6. ANNOUNCED 상태에서만 참가 신청/승인 가능
7. 추가 힌트 응답 시 조각 1개 선택 가능
8. 선택 조각이 요청 Explorer에게만 EXTRA_HINT Unlock 처리
9. GET /api/games/{game_id}/jigsaw-board/ 구현
10. Android 힌트 목록 화면에 퍼즐판 섹션 추가
11. 공개 조각은 이미지, 잠긴 조각은 회색 박스 + 자물쇠 표시
12. 기존 기능 회귀 없이 check/test/schema/build 통과
```

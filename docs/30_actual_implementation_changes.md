# 30. Actual Implementation Changes From Original Design

> Project: theTreasure  
> Purpose: 원래 설계서 이후 실제 구현 과정에서 수정/보완된 핵심 내용을 정리한다.  
> Date: 2026-06-05

이 문서는 `docs/21_jigsaw_hint_design.md`, `docs/23_jigsaw_unlock_board_design.md`,
`docs/25_treasure_ux_design_spec.md`, `docs/28_ai_treasure_photo_verification_design.md`
등의 초기 설계와 달라진 실제 구현 기준을 기록한다.

## 1. 용어 변경

초기 설계에서는 주요 단위를 `게임(Game)`으로 설명했으나, 화면 UX에서는 `퀘스트(Quest)`가 더 자연스럽다고 판단하여 사용자 화면의 표현을 변경했다.

| 초기 표현 | 실제 화면 표현 |
| --- | --- |
| Game / 게임 | Quest / 퀘스트 |
| My Games | Quests |
| Jigsaw Hints | Maps |
| Certificates | Voucher |
| Treasure Images | Treasures |
| 첫 번째 힌트 직소퍼즐 템플릿 / 보물지도 | 퀘스트 맵 |

주의:

- 내부 Django 모델명과 API path는 기존 호환성을 위해 `Game`, `/api/games/`를 유지한다.
- 사용자 화면, 문구, 네비게이션, 운영 흐름 설명은 `퀘스트` 기준으로 사용한다.

## 2. 네비게이션 구조 변경

상단 네비게이션은 다음 순서로 정리했다.

```text
Quests -> Maps -> Voucher -> Treasures -> Office -> Logout
```

`Office` 하위 메뉴:

```text
Dashboard
Manual
API Docs
Admin
```

초기 UX 문서의 `Dashboard`, `Manual`, `API Docs`, `Admin` 독립 메뉴 구조는 `Office` 드롭다운으로 통합되었다.

## 3. Treasure / Voucher / Quest Map 관계 변경

초기 설계에서는 퀘스트 생성 화면에서 보물/인증서/보물 기준 사진을 함께 입력하는 흐름이었다.

실제 구현에서는 운영 절차를 다음처럼 분리했다.

```text
Treasures 화면에서 보물 등록
-> Voucher 화면에서 보물에 1:1 연결된 Voucher 생성
-> Maps 화면에서 Voucher에 1:1 연결된 퀘스트 맵 생성
-> Quests 화면에서 퀘스트 맵을 선택해 퀘스트 생성
```

현재 관계:

```text
TreasureImage(보물)
1:1
Treasure(Voucher)
1:1
JigsawHintTemplate(Quest Map)
1:N 가능 구조의 Game.first Hint 연결
Game(Quest)
```

구현 기준:

- 보물 이미지는 `Treasures` 화면에서 먼저 등록한다.
- Voucher는 등록된 보물에 대해서만 생성할 수 있다.
- Voucher는 하나의 퀘스트 맵과 1:1로 연결된다.
- 새 퀘스트 만들기 화면에서는 Voucher나 보물을 직접 선택하지 않는다.
- 새 퀘스트 만들기 화면에서는 `퀘스트 맵`만 선택한다.
- 선택한 퀘스트 맵의 Voucher가 자동으로 퀘스트의 보상으로 연결된다.

## 4. Reward Type / Usage Note 제거

초기 설계에는 `reward_type`, `usage_note`가 있었다.

실제 구현에서는 보상 유형을 Voucher 하나로 고정했기 때문에 다음 항목을 제거했다.

- `Treasure.reward_type`
- `Treasure.usage_note`
- Voucher 생성 모달의 `Reward Type` 입력
- Voucher 생성 모달의 `Usage Note` 입력

Voucher 사용 안내는 화면 고정 문구와 운영 정책으로 처리한다.

## 5. 보물 기준 사진 흐름 변경

초기 AI 자동 검증 설계에서는 `TreasureReferencePhoto`를 퀘스트별 기준 사진으로 업로드하는 구조였다.

실제 구현에서는 퀘스트 생성 화면의 기준 사진 입력을 제거하고, `Treasures`에서 등록한 보물 이미지를 자동 검증 기준으로 사용한다.

현재 기준:

- Host는 `Treasures` 화면에서 보물 이미지를 등록한다.
- 등록된 보물은 Voucher와 1:1로 연결된다.
- Explorer 발견 신고 사진은 퀘스트의 Voucher가 연결한 보물 이미지와 비교된다.
- Explorer/Audience API에는 기준 보물 이미지 URL을 노출하지 않는다.

참고:

- 호환성 때문에 일부 기존 reference photo 모델/서비스 코드가 남아 있을 수 있다.
- 운영 화면 기준으로는 `보물 기준 사진` 별도 업로드 흐름을 사용하지 않는다.

## 6. 직소퍼즐 힌트 생성 흐름 변경

초기 직소퍼즐 설계는 다음 단계를 포함했다.

```text
이미지 업로드
-> 조각 생성
-> 첫 조각 선택
-> 선택 조각 확정
-> final_hint_image 생성
```

실제 구현에서는 이 흐름을 단순화했다.

현재 흐름:

```text
Maps 화면
-> 퀘스트 맵 만들기
-> Voucher 선택
-> 원본 이미지 업로드
-> 저장 즉시 조각 자동 생성
-> 상태 CONFIRMED
```

제거된 개념:

- `selected_piece`
- `final_hint_image`
- `첫 조각`
- 수동 `조각 생성` 버튼
- `조각 선택`
- `선택 조각 확정`
- `보관`

운영 기준:

- 하나의 업로드 이미지에 대한 조각 생성은 저장 시 딱 한 번만 수행한다.
- 같은 이미지를 다시 쓰려면 동일 이미지를 새로 업로드해 새 퀘스트 맵을 만든다.
- 조각 수를 바꾸려면 기존 미사용 맵을 삭제하고 다시 업로드한다.
- 퀘스트에 사용 중이거나 완료된 맵은 삭제할 수 없다.

## 7. 첫 조각 자동 공개 제거

초기 `Jigsaw Unlock Board` 설계는 퀘스트 시작 시 `selected_piece`를 모든 승인 Explorer에게 `FIRST_HINT`로 공개했다.

실제 구현에서는 첫 조각 개념을 제거했으므로 퀘스트 시작 시 자동 조각 공개도 제거했다.

현재 기준:

- 퀘스트 시작은 첫 힌트를 `PUBLISHED`로 만들고 퀘스트를 `IN_PROGRESS`로 전환한다.
- 조각 공개는 Host가 퀘스트 지휘실에서 참가자 승인 또는 추가 힌트 요청 응답 과정에서 직접 결정한다.
- `FIRST_HINT` unlock reason은 과거 호환성 값으로 남아 있을 수 있으나 신규 운영 흐름에서는 사용하지 않는다.

## 8. Host 퀘스트 지휘실의 퀘스트 맵 조작

퀘스트 상세/관리 화면에는 이 퀘스트에 연결된 조각난 퀘스트 맵을 표시한다.

각 조각은 기본적으로 같은 크기의 가림판으로 덮여 있다.

조작 흐름:

```text
Open
-> 가림판 반투명
-> 버튼 텍스트 close
-> Confirm 버튼 표시
-> Confirm 클릭
-> 가림판과 Open/close/Confirm 버튼 제거
-> 확정된 조각은 다시 열거나 닫을 수 없음
```

확정 상태는 브라우저 `localStorage`에 저장된다.

의도:

- Host가 참가자별로 어떤 조각을 공개할지 화면에서 직접 고른다.
- 서버 모델을 추가하지 않고 운영 화면의 임시 조작 상태를 저장한다.
- 실제 Explorer에게 공개되는 상태는 버튼 클릭 시 `JigsawPieceUnlock`으로 서버에 저장한다.

## 9. 참가 승인과 퀘스트 맵 조각 공개 연결

초기 설계에서는 참가 승인은 참가 상태만 바꾸고, 첫 조각 공개는 퀘스트 시작 시 일괄 수행하는 흐름이었다.

실제 구현에서는 Host가 현재 퀘스트 맵에서 열어 둔 조각 상태를 참가 승인 시점에 저장한다.

현재 흐름:

```text
Explorer 참가 신청
-> Host가 퀘스트 지휘실에서 공개할 조각을 Open 또는 Confirm
-> Participants 테이블에서 해당 Explorer 승인
-> 현재 열린/확정 조각 ID들이 승인 POST에 포함됨
-> 해당 Explorer의 JigsawPieceUnlock 생성
-> 앱에서 해당 Explorer만 그 조각을 볼 수 있음
```

승인 후:

- Participants 테이블의 승인/거절 버튼은 사라진다.
- 퀘스트 맵 헤더 중앙에 승인된 Explorer 이름 버튼이 표시된다.

## 10. 추가 힌트 요청과 퀘스트 맵 조각 공개 연결

초기 설계에서는 Host가 별도 `Hint Response` 화면에서 응답 텍스트/이미지와 함께 조각 1개를 선택해 공개하는 방식이었다.

실제 구현에서는 퀘스트 지휘실의 퀘스트 맵과 참가자 버튼으로 더 직접적인 흐름을 추가했다.

현재 흐름:

```text
Explorer가 앱에서 추가 힌트 요청
-> Host 퀘스트 지휘실의 해당 Explorer 버튼이 황금색으로 깜빡임
-> Host가 닫힌 조각 중 하나를 Open
-> Confirm
-> 깜빡이는 Explorer 버튼 클릭
-> 해당 Explorer에게 열린/확정 조각이 EXTRA_HINT로 추가 공개
-> HintRequest 상태 RESPONDED
```

특징:

- 추가 힌트 요청이 없는 Explorer 버튼은 비활성화된다.
- 공개 결과는 `JigsawPieceUnlock`으로 저장된다.
- 앱은 기존 `/api/games/{game_id}/jigsaw-board/` API를 통해 추가 공개 조각을 표시한다.
- 기존 `Hint Response` 화면의 텍스트/이미지 응답 기능은 유지된다.

## 11. Android 이미지 로딩 수정

앱에서 공개된 조각의 `image_url`은 정상 응답되지만, 이미지가 빈 칸으로 보이는 문제가 있었다.

원인:

- Compose `NetworkImage()`에서 bitmap state를 `remember` 없이 생성했다.
- recomposition 시 bitmap이 다시 `null`로 초기화되었다.

수정:

```kotlin
var bitmap by remember(url) { mutableStateOf<android.graphics.Bitmap?>(null) }
```

같은 이유로 `LocalUriImage()`도 `remember(uri)` 기준으로 수정했다.

## 12. Manual / Theme / Message 위치 보강

초기 UX 설계 이후 다음 사항이 추가 또는 보완되었다.

- `Manual` 문서 브라우저 화면 추가
- `docs/` 문서를 웹에서 탐색할 수 있는 화면 구성
- default/dark theme toggle 추가
- dark mode 버튼 색상 체계 조정
- navbar hamburger dark mode 가시성 보정
- 상단 메시지 영역을 footer 바로 위로 이동
- 메시지 박스의 불필요한 외곽선/배경 제거

## 13. 현재 추천 운영 순서

실제 구현 기준으로 Host 운영 순서는 다음과 같다.

```text
1. Treasures 화면에서 보물 등록
2. Voucher 화면에서 보물에 연결된 Voucher 생성
3. Maps 화면에서 Voucher를 선택해 퀘스트 맵 생성
4. Quests 화면에서 새 퀘스트 만들기
5. 새 퀘스트 만들기에서 퀘스트 맵 선택
6. 퀘스트 공표
7. Explorer 앱에서 참가 신청
8. Host가 퀘스트 맵에서 공개할 조각을 Open/Confirm
9. Host가 Explorer 참가 승인
10. Explorer 앱에서 자기 퀘스트 맵 확인
11. Explorer가 추가 힌트 요청
12. Host가 추가 공개할 조각을 Open/Confirm
13. Host가 깜빡이는 Explorer 버튼 클릭
14. Explorer 앱에서 추가 공개 조각 확인
15. Explorer가 발견 신고
16. 서버 자동 검증 또는 Host 수동 승인
17. Voucher/인증 결과 확인
```

## 14. 설계서 개정 필요 항목

다음 문서는 실제 구현 기준으로 추후 개정하는 것이 좋다.

| 문서 | 개정 필요 내용 |
| --- | --- |
| `02_terms_definition.md` | 게임/인증서 중심 용어를 퀘스트/Voucher/Map/Treasure 기준으로 정리 |
| `05_database_design.md` | TreasureImage, Voucher, JigsawHintTemplate 1:1 관계 반영 |
| `06_api_design.md` | 사용자 표현은 Quest로 정리하되 API path 유지 사유 설명 |
| `21_jigsaw_hint_design.md` | selected_piece, final_hint_image, 첫 조각 개념 제거 |
| `23_jigsaw_unlock_board_design.md` | 퀘스트 시작 시 FIRST_HINT 자동 unlock 제거 |
| `25_treasure_ux_design_spec.md` | 네비게이션, Manual, 메시지 위치, map 조작 UI 반영 |
| `28_ai_treasure_photo_verification_design.md` | TreasureReferencePhoto 중심 설계를 TreasureImage 기준 검증으로 수정 |
| `thetreasure_user_guide.md` | 실제 운영 순서와 화면명으로 최신화 |

## 15. 호환성 메모

- 내부 모델명 `Game`, 기존 API path `/api/games/`는 유지한다.
- `TreasureReferencePhoto`, `FIRST_HINT` 등 일부 과거 설계 요소는 호환성 또는 마이그레이션 이력 때문에 코드에 남아 있을 수 있다.
- 운영 화면 기준의 최신 기능 흐름은 이 문서를 우선 참조한다.

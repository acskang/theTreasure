# 22. Codex Jigsaw Hint Prompt

> Project: 보물찾기 Treasure Hunt Service  
> Feature: 직소퍼즐 힌트 만들기  
> Current Directory: `theTreasure/`  
> Docs Location: `./docs/*`  
> Backend: Django + DRF  
> Web UI: Django Template + Bootstrap 5  
> DB: sqlite3  
> Image Processing: Pillow  

## Codex 실행 프롬프트

```text
너는 현재 `theTreasure` Django 프로젝트에서 직소퍼즐 힌트 만들기 기능을 구현하는 Codex 개발자이다.

현재 작업 위치는 Django root directory인 `theTreasure/`이다.

먼저 아래 문서를 반드시 읽고 요구사항을 이해하라.

- ./docs/21_jigsaw_hint_design.md
- ./docs/04_backend_design.md
- ./docs/05_database_design.md
- ./docs/08_host_web_design.md
- ./docs/10_security_privacy_design.md

이번 작업의 목표:
Host가 Django 웹에서 보물 숨긴 장소 사진을 업로드하고, 3x3/4x4/5x5/6x6 중 하나를 선택하면 서버가 사진을 중앙 정사각형 crop 후 N x N 격자로 분할한다. Host가 생성된 조각 중 하나를 선택하고 확정하면, 선택 조각이 final_hint_image로 저장된다. 이후 게임 생성 또는 첫 번째 힌트 등록 화면에서 CONFIRMED 상태의 직소퍼즐 힌트를 선택하여 기존 Hint.image로 사용할 수 있어야 한다.

중요:
- 기존 MVP 1차 기능을 절대 깨뜨리지 마라.
- 기존 직접 이미지 업로드 방식은 반드시 유지하라.
- Android 앱 API는 가능하면 변경하지 마라. 직소퍼즐 힌트는 최종적으로 기존 Hint.image로 연결되므로 Android는 기존 힌트 이미지처럼 보면 된다.
- GPS, WebSocket, QR, 실제 직소퍼즐 모양, Android 퍼즐판 UI는 구현하지 마라.
- 이번 구현은 격자형 사각 조각 방식이다.

구현할 모델:
1. JigsawHintTemplate
2. JigsawHintPiece

JigsawHintTemplate 필드:
- created_by: FK User
- title: CharField
- original_image: ImageField upload_to jigsaw/originals/
- cropped_image: ImageField upload_to jigsaw/cropped/, null/blank
- grid_size: PositiveSmallIntegerField, choices 3,4,5,6
- selected_piece: FK JigsawHintPiece, null/blank
- final_hint_image: ImageField upload_to jigsaw/final/, null/blank
- status: DRAFT, GENERATED, CONFIRMED, ARCHIVED
- created_at
- updated_at

JigsawHintPiece 필드:
- template: FK JigsawHintTemplate, related_name pieces
- row: PositiveSmallIntegerField
- col: PositiveSmallIntegerField
- piece_index: PositiveSmallIntegerField
- image: ImageField upload_to jigsaw/pieces/
- is_selected: BooleanField default False
- created_at

제약:
- unique(template, row, col)
- unique(template, piece_index)

이미지 처리 정책:
1. Pillow를 사용한다.
2. original_image는 보존한다.
3. 중앙 정사각형 crop을 수행한다.
4. crop 결과를 cropped_image로 저장한다.
5. grid_size 기준 N x N으로 분할한다.
6. 모든 조각은 동일 크기로 저장한다.
7. 각 조각은 JigsawHintPiece로 저장한다.
8. 선택 조각 확정 시 selected_piece.image를 final_hint_image로 복사 저장한다.

서비스 파일:
- 가능하면 games/jigsaw_services.py를 새로 만든다.

구현할 서비스 함수:
- generate_jigsaw_pieces(template)
- select_jigsaw_piece(template, piece, actor)
- confirm_jigsaw_template(template, actor)
- copy_jigsaw_final_image_to_hint(template, hint)

generate_jigsaw_pieces 요구사항:
- template.original_image를 연다.
- 중앙 정사각형 crop을 한다.
- cropped_image를 저장한다.
- 기존 pieces가 있으면 삭제 후 재생성한다.
- grid_size x grid_size 개수만큼 조각을 생성한다.
- template.status를 GENERATED로 변경한다.
- selected_piece, final_hint_image, 기존 선택 상태는 초기화한다.

select_jigsaw_piece 요구사항:
- piece.template이 template과 일치해야 한다.
- 현재 로그인 Host가 template.created_by와 같아야 한다.
- 같은 template의 모든 piece.is_selected를 False로 변경한다.
- 선택 piece.is_selected=True
- template.selected_piece=piece
- template 저장

confirm_jigsaw_template 요구사항:
- template.selected_piece가 있어야 한다.
- selected_piece.image를 final_hint_image로 복사 저장한다.
- template.status=CONFIRMED
- 저장

Host 웹 URL을 추가하라:
- /host/jigsaw-hints/
- /host/jigsaw-hints/create/
- /host/jigsaw-hints/<id>/
- /host/jigsaw-hints/<id>/generate/
- /host/jigsaw-hints/<id>/select-piece/<piece_id>/
- /host/jigsaw-hints/<id>/confirm/
- /host/jigsaw-hints/<id>/archive/

Host 웹 화면:
1. 직소퍼즐 힌트 목록
2. 새 직소퍼즐 힌트 만들기
3. 직소퍼즐 힌트 상세
4. 퍼즐 조각 격자판
5. 선택 조각 미리보기
6. 확정 버튼
7. 보관 버튼

UI 요구사항:
- Bootstrap 5 사용
- Host 대시보드 또는 Navbar에 직소퍼즐 힌트 보관함 링크 추가
- 목록에서 original_image와 final_hint_image 썸네일 표시
- 상세 화면에서 grid_size에 맞는 CSS grid로 조각 표시
- 선택된 조각은 border 또는 badge로 표시
- CONFIRMED 상태이면 final_hint_image를 크게 보여준다.

권한:
- 로그인 필요
- 본인이 만든 JigsawHintTemplate만 조회/수정/선택/확정/보관 가능
- 다른 Host의 템플릿 접근 시 403 또는 안전한 redirect 처리

기존 게임 생성/첫 번째 힌트 등록 화면 수정:
1. 기존 직접 이미지 업로드 방식은 유지한다.
2. CONFIRMED 상태의 JigsawHintTemplate을 선택할 수 있는 필드를 추가한다.
3. 선택 가능한 템플릿은 created_by=request.user, status=CONFIRMED, final_hint_image 존재 조건을 만족해야 한다.
4. Host가 직접 이미지도 업로드하고 JigsawHintTemplate도 선택한 경우에는 둘 중 하나만 선택하도록 validation 한다.
5. JigsawHintTemplate을 선택한 경우 template.final_hint_image를 새 Hint.image로 복사 저장한다.
6. Hint.hint_type은 IMAGE 또는 TEXT_IMAGE로 설정한다.
7. 기존 Android 힌트 API 응답 구조는 바꾸지 않는다.

Admin:
- JigsawHintTemplate, JigsawHintPiece를 admin.py에 등록한다.
- list_display, list_filter, search_fields를 적절히 설정한다.

테스트:
1. 모델 생성 테스트
2. 이미지 분할 테스트
3. grid_size=3이면 9개, 4이면 16개, 5이면 25개, 6이면 36개 조각 생성 확인
4. selected_piece 선택 테스트
5. confirm 후 final_hint_image 생성 테스트
6. 다른 사용자가 접근할 수 없는지 권한 테스트
7. JigsawHintTemplate 선택 시 Hint.image로 복사되는지 테스트

검증 명령:
- python3 manage.py check
- python3 manage.py makemigrations
- python3 manage.py migrate
- python3 manage.py test

작업 후 최종 보고 형식:

[직소퍼즐 힌트 기능 구현 결과]

1. 구현 요약
- 내용:

2. 추가/수정한 모델
- 내용:

3. 추가/수정한 Host 웹 화면
- URL:
- 설명:

4. 게임 생성/첫 힌트 등록 연동
- 내용:

5. 이미지 처리 방식
- 내용:

6. 테스트/검증
- python3 manage.py check:
- makemigrations/migrate:
- python3 manage.py test:

7. 변경 파일
- 파일 목록:

8. 남은 리스크/확장 과제
- 항목:
```

## 완료 기준

1. Host가 직소퍼즐 힌트 보관함에 접근 가능
2. Host가 원본 사진과 grid_size를 입력해 템플릿 생성 가능
3. 조각 생성 버튼으로 N x N 조각 생성 가능
4. Host가 조각 1개 선택 가능
5. 선택 조각 미리보기 가능
6. 확정 시 final_hint_image 생성 가능
7. CONFIRMED 템플릿이 게임 생성/첫 힌트 등록에서 선택 가능
8. 선택된 final_hint_image가 실제 Hint.image로 사용됨
9. 기존 Android 힌트 조회 API에서 이미지 URL이 정상 반환됨
10. 기존 직접 이미지 업로드 기능이 유지됨
11. check/migrate/test 통과

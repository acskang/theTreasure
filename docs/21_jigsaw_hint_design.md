# 21. Jigsaw Hint Design

> Project: 보물찾기 Treasure Hunt Service  
> Feature: 직소퍼즐 힌트 만들기  
> Backend: Django Web Framework  
> App: `games`  
> Web UI: Django Template + Bootstrap 5  
> Image Processing: Pillow  
> Docs Location: `./docs/*`

## 1. 기능 개요

직소퍼즐 힌트 만들기 기능은 Host가 보물 숨긴 장소 사진을 업로드하고, 사진을 격자형 퍼즐 조각으로 나눈 뒤, 그중 한 조각을 선택하여 첫 번째 힌트 이미지로 만드는 기능이다.

기본 흐름:

```text
Host가 직소퍼즐 힌트 만들기 화면 진입
→ 원본 사진 업로드
→ grid_size 선택: 3x3, 4x4, 5x5, 6x6
→ 서버가 원본 사진을 중앙 정사각형 crop
→ N x N 격자로 이미지 분할
→ JigsawHintPiece 조각 생성
→ Host가 조각 1개 선택
→ 선택 조각 미리보기
→ 확정
→ final_hint_image 생성
→ JigsawHintTemplate 상태 CONFIRMED
→ 게임 생성 또는 첫 번째 힌트 등록 화면에서 선택 가능
```

## 2. 구현 범위

### 포함

| 항목 | 설명 |
|---|---|
| Host 웹 직소퍼즐 힌트 보관함 | Host가 미리 직소퍼즐 힌트를 생성/관리 |
| 원본 사진 업로드 | 보물 숨긴 장소 사진 업로드 |
| grid_size 프리셋 | 3x3, 4x4, 5x5, 6x6 |
| 중앙 정사각형 crop | 원본 비율과 관계없이 동일 크기 조각 생성 |
| N x N 격자 분할 | 격자형 사각 조각 생성 |
| 조각별 이미지 저장 | JigsawHintPiece 모델로 저장 |
| 조각 1개 선택 | Host가 힌트로 쓸 조각 선택 |
| final_hint_image 생성 | 선택 조각을 최종 힌트 이미지로 복사 저장 |
| 게임 생성/첫 힌트 등록 연동 | CONFIRMED 템플릿 선택 가능 |
| 기존 직접 이미지 업로드 유지 | 기존 기능 영향 없음 |

### 제외

| 항목 | 설명 |
|---|---|
| 실제 직소퍼즐 모양 조각 | 1차 구현에서는 제외 |
| 여러 조각 동시 공개 | 확장 기능 |
| Android 퍼즐판 UI | 1차는 기존 Hint.image로 표시 |
| Explorer 퍼즐 맞추기 | 확장 기능 |
| Host crop 영역 직접 선택 | 확장 기능 |

## 3. 데이터 모델

### 3.1 JigsawHintTemplate

`JigsawHintTemplate`은 특정 게임에 아직 연결되지 않은 재사용 가능한 직소퍼즐 힌트 재료이다.

| 필드 | 타입 | 설명 |
|---|---|---|
| created_by | FK User | 템플릿을 만든 Host |
| title | CharField | 템플릿 제목 |
| original_image | ImageField | Host가 업로드한 원본 이미지 |
| cropped_image | ImageField | 중앙 정사각형 crop 결과 이미지 |
| grid_size | PositiveSmallIntegerField | 3, 4, 5, 6 중 하나 |
| selected_piece | FK JigsawHintPiece nullable | Host가 선택한 조각 |
| final_hint_image | ImageField nullable | 실제 Hint.image로 사용할 최종 힌트 이미지 |
| status | CharField choices | DRAFT, GENERATED, CONFIRMED, ARCHIVED |
| created_at | DateTimeField | 생성 시각 |
| updated_at | DateTimeField | 수정 시각 |

상태값:

| 상태값 | 의미 |
|---|---|
| DRAFT | 사진 업로드 후 조각 생성 전 또는 선택 전 |
| GENERATED | 조각 분할 완료 후 선택 가능한 상태 |
| CONFIRMED | Host가 조각을 선택하고 final_hint_image가 생성된 상태 |
| ARCHIVED | 더 이상 사용하지 않는 상태 |

grid_size:

| grid_size | 총 조각 수 |
|---:|---:|
| 3 | 9 |
| 4 | 16 |
| 5 | 25 |
| 6 | 36 |

### 3.2 JigsawHintPiece

| 필드 | 타입 | 설명 |
|---|---|---|
| template | FK JigsawHintTemplate | 소속 템플릿 |
| row | PositiveSmallIntegerField | 행 번호, 0부터 시작 |
| col | PositiveSmallIntegerField | 열 번호, 0부터 시작 |
| piece_index | PositiveSmallIntegerField | 조각 순서 |
| image | ImageField | 조각 이미지 |
| is_selected | BooleanField | 최종 선택된 조각 여부 |
| created_at | DateTimeField | 생성 시각 |

제약:

```text
unique(template, row, col)
unique(template, piece_index)
```

## 4. 이미지 처리 정책

Pillow를 사용한다.

1. 원본 이미지는 보존한다.
2. 원본 이미지를 중앙 정사각형으로 crop한다.
3. crop 결과를 `cropped_image`로 저장한다.
4. crop 이미지를 grid_size 기준 N x N으로 나눈다.
5. 모든 조각은 동일 크기로 저장한다.
6. 각 조각은 `JigsawHintPiece`로 저장한다.
7. Host가 조각을 확정하면 선택 조각을 `final_hint_image`로 복사 저장한다.

중앙 crop 계산:

```python
side = min(width, height)
left = (width - side) // 2
top = (height - side) // 2
right = left + side
bottom = top + side
```

저장 경로 추천:

```text
media/jigsaw/originals/
media/jigsaw/cropped/
media/jigsaw/pieces/
media/jigsaw/final/
```

## 5. 서비스 함수

`games/jigsaw_services.py` 또는 `games/services.py`에 구현한다.

```python
generate_jigsaw_pieces(template)
select_jigsaw_piece(template, piece, actor)
confirm_jigsaw_template(template, actor)
copy_jigsaw_final_image_to_hint(template, hint)
```

### generate_jigsaw_pieces

- original_image를 연다.
- 중앙 정사각형 crop을 수행한다.
- cropped_image를 저장한다.
- 기존 pieces가 있으면 삭제 후 재생성한다.
- grid_size x grid_size 개수만큼 조각을 생성한다.
- template.status를 GENERATED로 변경한다.
- selected_piece와 final_hint_image는 초기화한다.

### select_jigsaw_piece

- piece.template이 template과 일치해야 한다.
- actor가 template.created_by와 같아야 한다.
- 같은 template의 모든 piece.is_selected를 False로 변경한다.
- 선택 piece.is_selected=True로 변경한다.
- template.selected_piece=piece로 저장한다.

### confirm_jigsaw_template

- selected_piece가 있어야 한다.
- selected_piece.image를 final_hint_image로 복사 저장한다.
- template.status=CONFIRMED로 변경한다.

## 6. Host 웹 화면

URL 예시:

```text
/host/jigsaw-hints/
/host/jigsaw-hints/create/
/host/jigsaw-hints/<id>/
/host/jigsaw-hints/<id>/generate/
/host/jigsaw-hints/<id>/select-piece/<piece_id>/
/host/jigsaw-hints/<id>/confirm/
/host/jigsaw-hints/<id>/archive/
```

화면:

| 화면 | 설명 |
|---|---|
| 직소퍼즐 힌트 목록 | 내가 만든 템플릿 목록 |
| 새 직소퍼즐 힌트 만들기 | title, original_image, grid_size 입력 |
| 직소퍼즐 힌트 상세 | 원본, crop 이미지, 조각 격자판, 선택 미리보기 |
| 확정 화면/버튼 | final_hint_image 생성 |
| 보관 버튼 | ARCHIVED 상태 변경 |

UI 기준:

- Bootstrap 5 사용
- Host 대시보드 또는 Navbar에 직소퍼즐 힌트 보관함 링크 추가
- 조각은 CSS grid로 표시
- 선택된 조각은 border 또는 badge로 표시
- CONFIRMED 상태에서는 final_hint_image를 표시

## 7. 기존 게임 생성/첫 번째 힌트 등록 연동

기존 직접 이미지 업로드 방식은 유지한다.

추가로 다음 선택 옵션을 제공한다.

```text
힌트 이미지 방식:
- 직접 이미지 업로드
- 직소퍼즐 힌트 보관함에서 선택
```

선택 가능한 템플릿:

```python
JigsawHintTemplate.objects.filter(
    created_by=request.user,
    status="CONFIRMED",
    final_hint_image__isnull=False,
)
```

적용 방식:

- Host가 JigsawHintTemplate을 선택하면 `template.final_hint_image`를 새 `Hint.image`로 복사한다.
- 기존 Hint 모델을 그대로 사용한다.
- Android 앱 API는 변경하지 않는다.
- Explorer는 기존 힌트 이미지처럼 확인한다.

## 8. 권한 정책

| 기능 | 권한 |
|---|---|
| 목록 | 로그인 사용자, 본인 템플릿만 |
| 생성 | 로그인 사용자 |
| 조각 생성 | 템플릿 생성자만 |
| 조각 선택 | 템플릿 생성자만 |
| 확정 | 템플릿 생성자만 |
| 게임 힌트로 선택 | 생성자 + CONFIRMED 상태만 |
| 보관 | 템플릿 생성자만 |

## 9. 검증 기준

명령:

```bash
python3 manage.py check
python3 manage.py makemigrations
python3 manage.py migrate
python3 manage.py test
```

수동 검증:

1. Host 로그인
2. 직소퍼즐 힌트 보관함 진입
3. 새 직소퍼즐 힌트 생성
4. 이미지 업로드
5. 4x4 선택
6. 조각 생성
7. 16개 조각 생성 확인
8. 조각 하나 선택
9. 미리보기 확인
10. 확정
11. final_hint_image 생성 확인
12. 게임 생성 또는 첫 힌트 등록에서 해당 템플릿 선택
13. Explorer 앱/API에서 힌트 이미지 확인

## 10. 확장 계획

| 확장 기능 | 설명 |
|---|---|
| 여러 조각 선택 | 추가 힌트마다 여러 조각 공개 |
| Android 퍼즐판 UI | 잠긴 조각/공개 조각을 앱에서 격자판으로 표시 |
| 실제 직소퍼즐 모양 | 투명 PNG 마스크와 곡선 조각 생성 |
| Host crop 영역 선택 | 원본 사진에서 중요한 영역 직접 선택 |
| 퀘스트 완료 연동 | 퀘스트 완료 시 추가 조각 자동 공개 |

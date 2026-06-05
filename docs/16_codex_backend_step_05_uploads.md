# 16. Codex Backend Step 05 - Image Uploads

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

힌트 이미지와 발견 신고 인증 사진 업로드를 안정화한다.

## Codex 실행 프롬프트

```text
너는 Django 이미지 업로드 기능 구현을 담당한다.

전제:
- Django root directory: theTreasure
- Django app: games
- MEDIA_ROOT 로컬 저장 사용
- 힌트 이미지: media/hints/
- 발견 인증 사진: media/claims/
- 기존 기능을 깨뜨리지 않는다.

이번 단계 작업:
1. settings.py의 MEDIA_URL, MEDIA_ROOT 확인
2. 개발 환경에서 config/urls.py media serving 확인
3. Hint.image upload_to="hints/" 확인
4. TreasureClaim.claim_image upload_to="claims/" 확인
5. Host 웹의 힌트 생성/응답 form에서 이미지 업로드가 정상 동작하도록 enctype multipart/form-data 적용
6. Host 웹의 발견 신고 상세에서 claim_image를 미리보기로 표시
7. API /claims/에서 multipart 업로드가 동작하도록 parser_classes 설정
8. serializer에서 image URL을 반환하도록 구현
9. 업로드 파일 검증을 추가한다.
   - 이미지 파일 필수 여부는 claim_image에는 필수
   - Hint.image는 힌트 유형에 따라 선택 가능
   - 과도하게 큰 파일 제한은 간단한 validator로 구현 가능
10. python manage.py check 통과

주의:
- DB에 이미지 바이너리를 저장하지 않는다.
- media 디렉토리가 없으면 생성되도록 한다.
- 기존 migration이 필요하면 안전하게 생성한다.
```
```

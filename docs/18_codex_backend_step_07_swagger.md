# 18. Codex Backend Step 07 - Swagger / OpenAPI

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

drf-spectacular + Swagger UI로 API 문서화를 완료한다.

## Codex 실행 프롬프트

```text
너는 DRF API 문서화 작업을 담당한다.

전제:
- Django root directory: theTreasure
- Django app: games
- drf-spectacular 사용
- 기존 API 동작을 깨뜨리지 않는다.

이번 단계 작업:
1. drf_spectacular 설정 확인
2. /api/schema/ URL 제공
3. /api/docs/ Swagger UI URL 제공
4. API View에 필요한 @extend_schema 설명을 추가한다.
5. request/response serializer가 Swagger에 잘 보이게 정리한다.
6. multipart 업로드 API인 /api/games/<game_id>/claims/가 문서에서 파일 업로드로 보이게 설정한다.
7. 인증 방식 Token Authentication이 문서에 드러나게 한다.
8. 주요 API description을 한국어로 작성한다.
9. python manage.py spectacular --file schema.yml 또는 equivalent 명령이 가능하면 검증한다.
10. python manage.py check 통과

문서화 대상 API:
- POST /api/auth/login/
- GET /api/games/
- GET /api/games/<game_id>/
- POST /api/games/<game_id>/join/
- GET /api/games/<game_id>/my-participation/
- GET /api/games/<game_id>/hints/
- POST /api/games/<game_id>/hint-requests/
- POST /api/games/<game_id>/claims/
- GET /api/certificates/
- GET /api/games/<game_id>/audience/status/
- GET /api/games/<game_id>/audience/events/
```
```

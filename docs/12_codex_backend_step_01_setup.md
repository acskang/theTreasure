# 12. Codex Backend Step 01 - Django Project Setup

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

기존 또는 새 Django root directory `theTreasure/`에서 Django 프로젝트 기본 설정을 완료한다. Python 가상환경 이름은 `dj5`이다.

## Codex 실행 프롬프트

```text
너는 Django 5 기반 백엔드 구현을 담당한다.

프로젝트 조건:
- Python 가상환경 이름: dj5
- Django root directory: theTreasure
- Django project package: config
- Django app name: games
- DB: sqlite3
- 문서 위치: theTreasure/docs/*
- Android 앱 위치: theTreasure/mobile/*
- Host 웹 UI: Django Template + Bootstrap 5
- Android API: Django REST Framework
- Android 인증: DRF Token Authentication
- API 문서: drf-spectacular + Swagger UI
- 이미지 업로드: MEDIA_ROOT 로컬 저장

이번 단계에서 할 일:
1. theTreasure 디렉토리가 없으면 생성한다.
2. Django 프로젝트가 없으면 config 프로젝트를 생성한다.
3. games 앱이 없으면 생성한다.
4. 필요한 패키지를 requirements.txt에 정리한다.
   - django
   - djangorestframework
   - drf-spectacular
   - pillow
5. config/settings.py에 다음을 설정한다.
   - games
   - rest_framework
   - rest_framework.authtoken
   - drf_spectacular
   - MEDIA_URL
   - MEDIA_ROOT
   - STATIC_URL
   - templates DIRS
   - REST_FRAMEWORK 기본 설정
6. config/urls.py에 다음을 연결한다.
   - admin/
   - accounts/
   - games 웹 URL include 자리
   - api/ URL include 자리
   - api/schema/
   - api/docs/
   - 개발 환경 media serving
7. templates/base.html 기본 Bootstrap 5 레이아웃을 만든다.
8. templates/registration/login.html을 만든다.
9. 회원가입 화면을 위한 기본 URL/View/Form을 준비한다.
10. python manage.py check가 통과되게 한다.

주의:
- 기존 파일이 있으면 파괴하지 말고 필요한 부분만 안전하게 수정한다.
- 현재 서비스 기능을 깨뜨리지 않는다.
- 각 변경 파일을 요약해서 보고한다.
```
```

## 완료 기준

```bash
python manage.py check
```

통과.

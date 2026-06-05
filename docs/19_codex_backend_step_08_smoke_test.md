# 19. Codex Backend Step 08 - Test Data & Smoke Test

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 목표

백엔드 MVP 1차 전체 흐름을 검증할 수 있는 테스트 데이터와 smoke test를 만든다.

## Codex 실행 프롬프트

```text
너는 Django 백엔드 테스트와 검증 작업을 담당한다.

전제:
- Django root directory: theTreasure
- Django app: games
- 기존 기능을 깨뜨리지 않는다.

이번 단계 작업:
1. 테스트 사용자 생성 management command 작성
   - host1 / password
   - explorer1 / password
   - explorer2 / password
   - audience1 / password
2. 샘플 게임 생성 command 작성
   - Host: host1
   - Treasure: 1만원 교환권
   - Game: 강남역 보물찾기
   - participation_type: APPROVAL 또는 FIRST_COME 샘플 각각 가능하면 생성
   - max_explorers: 5
   - audience_enabled: True
   - 첫 번째 힌트 샘플 생성
3. API smoke test 문서 또는 pytest/unittest 작성
4. 다음 흐름을 검증한다.
   - 로그인 API token 발급
   - Game Board 조회
   - 게임 상세 조회
   - 참가 신청
   - Host 승인
   - 힌트 조회
   - 추가 힌트 요청
   - Host 추가 힌트 제공
   - 발견 신고 생성
   - Host 발견 승인
   - 인증서 발급 확인
   - Audience status/events 조회
   - 인증서 redeem
5. Django TestCase 또는 management command로 최소 검증 가능하게 한다.
6. README 또는 docs에 실행 방법을 기록한다.
7. python manage.py check 통과
8. 가능하면 python manage.py test 통과

주의:
- 이미지 업로드 테스트는 SimpleUploadedFile을 사용한다.
- 외부 서비스 의존성은 만들지 않는다.
- sqlite3 기준으로 동작해야 한다.
```
```

## 추천 테스트 명령

```bash
python manage.py check
python manage.py test
python manage.py create_demo_data
```

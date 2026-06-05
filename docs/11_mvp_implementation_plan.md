# 11. MVP Implementation Plan

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. 구현 순서

백엔드 구현은 8단계로 진행한다.

| 단계 | 문서 | 목표 |
|---|---|---|
| 1 | 12_codex_backend_step_01_setup.md | Django 프로젝트 기본 설정 |
| 2 | 13_codex_backend_step_02_models.md | games 앱, 모델, 마이그레이션 |
| 3 | 14_codex_backend_step_03_host_web.md | Host 웹 UI |
| 4 | 15_codex_backend_step_04_api_auth.md | DRF API + Token 인증 |
| 5 | 16_codex_backend_step_05_uploads.md | 이미지 업로드 |
| 6 | 17_codex_backend_step_06_event_status.md | 이벤트 로그와 상태 전이 |
| 7 | 18_codex_backend_step_07_swagger.md | Swagger/OpenAPI |
| 8 | 19_codex_backend_step_08_smoke_test.md | 테스트 데이터와 smoke test |

Android 구현은 백엔드 API가 준비된 뒤 진행한다.

| 단계 | 문서 | 목표 |
|---|---|---|
| Android | 20_codex_android_app.md | Kotlin + Jetpack Compose 앱 구현 |

## 2. 백엔드 완료 기준

- Django 서버 실행 가능
- sqlite3 마이그레이션 성공
- 회원가입/로그인/로그아웃 가능
- Host가 게임 생성 가능
- Host가 게임 공표 가능
- Explorer API로 참가 신청 가능
- Host가 참가 승인/거절 가능
- Host가 첫 번째 힌트 공개 가능
- Explorer API로 힌트 조회 가능
- Explorer API로 추가 힌트 요청 가능
- Host가 추가 힌트 제공 가능
- Explorer API로 발견 신고 가능
- Host가 발견 승인 가능
- Treasure Certificate 자동 발급
- 게임 자동 종료
- Audience API로 상태/이벤트 조회 가능
- Swagger UI에서 API 확인 가능

## 3. Android 완료 기준

- 로그인 성공 후 토큰 저장
- Game Board 조회
- 게임 상세 조회
- 참가 신청
- 내 참가 상태 표시
- 힌트 목록 조회
- 추가 힌트 요청
- 발견 신고 메시지 + 이미지 업로드
- Audience 상태 조회
- Audience 이벤트 로그 조회
- 내 인증서 목록 조회
- 인증서 상세 조회

## 4. MVP 1차 검증 시나리오

1. Django 웹에서 user1 가입
2. user1이 Host로 게임 생성
3. 보물 정보 입력
4. 첫 번째 힌트 등록
5. 게임 공표
6. Android에서 user2 로그인
7. user2가 Game Board에서 게임 확인
8. user2가 참가 신청
9. Host가 승인
10. user2가 힌트 확인
11. user2가 추가 힌트 요청
12. Host가 개인 힌트 제공
13. user2가 추가 힌트 확인
14. user2가 발견 신고 제출
15. Host가 발견 승인
16. user2에게 인증서 발급
17. 게임 종료
18. Audience 상태와 이벤트 로그 확인
19. Host가 인증서 사용 완료 처리

# 10. Security & Privacy Design

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. 기본 보안 원칙

MVP 1차는 단순 구현이 목표이지만, 아래 보안 원칙은 반드시 지킨다.

1. 모든 Host 관리 화면은 로그인 필요
2. Host는 자신이 만든 게임만 관리 가능
3. Android API는 Token 인증 필요
4. Explorer는 참가 확정된 게임의 힌트만 볼 수 있음
5. 개인 힌트는 해당 Explorer만 볼 수 있음
6. 발견 신고는 참가 확정자만 제출 가능
7. 인증서는 소유자만 Android 앱에서 볼 수 있음
8. 인증서 사용 완료 처리는 해당 게임 Host만 가능

## 2. 권한 매트릭스

| 기능 | Host | Explorer | Audience |
|---|---:|---:|---:|
| 게임 생성 | 가능 | 가능하지만 Host로 활동 | 불가 |
| 내 게임 관리 | 가능 | 불가 | 불가 |
| Game Board 조회 | 가능 | 가능 | 가능 |
| 참가 신청 | 가능 | 가능 | 가능 |
| 힌트 조회 | Host는 관리 가능 | 참가 확정자만 가능 | 불가 |
| 추가 힌트 요청 | 불가 | 참가 확정자만 가능 | 불가 |
| 발견 신고 | 불가 | 참가 확정자만 가능 | 불가 |
| Audience 상태 조회 | 가능 | 가능 | 가능 |
| 인증서 조회 | Host는 자기 게임 인증서 | 소유 인증서 | 불가 |
| 인증서 사용 완료 | 해당 게임 Host | 불가 | 불가 |

## 3. 이미지 업로드 보안

- 업로드 파일 크기 제한 권장
- 이미지 확장자 검증
- Pillow를 통한 이미지 검증 권장
- `MEDIA_ROOT` 외부 경로 저장 금지
- 원본 파일명 그대로 노출 최소화

## 4. 힌트 노출 정책

| 사용자 | 공통 힌트 | 개인 힌트 |
|---|---:|---:|
| Host | 가능 | 가능 |
| 승인 Explorer | 가능 | 자기 것만 가능 |
| 미승인 Explorer | 불가 | 불가 |
| Audience | 불가 | 불가 |

## 5. 인증서 보안

- `certificate_code`는 충분히 예측 불가능한 값으로 생성
- `certificate_code`는 unique
- 인증서 상태는 서버 DB 기준
- 캡처 이미지가 아니라 서버 조회 결과를 진실의 원천으로 사용
- REDEEMED 상태 인증서는 다시 사용할 수 없음

## 6. Audience 개인정보 보호

MVP 1차에서는 실시간 위치 정보를 제공하지 않는다. 이벤트 로그에는 민감한 위치 정보나 인증 사진 URL을 노출하지 않는다.

## 7. 확장 기능 보안 고려

| 확장 기능 | 보안 고려 |
|---|---|
| GPS Quest | 위치 조작 방지, 정확도 검증 |
| Live Map | 익명화, 지연 표시, 대략 위치 |
| QR 검증 | 1회용 코드, 만료 처리 |
| WebSocket | 인증된 사용자만 구독 |

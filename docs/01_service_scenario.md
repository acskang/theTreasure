# 01. Service Scenario

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. 기본 시나리오

Host는 보물찾기 게임을 만든다. Host는 보물 정보를 등록하고 현실 세계 어딘가에 보물을 숨긴 뒤, 게임을 공표한다. 공표된 게임은 Game Board에 노출된다.

Explorer는 Android 앱에서 Game Board를 보고 관심 있는 게임에 참가 신청한다. 참가 방식이 선착순이면 정원이 남아 있을 때 즉시 참가 확정된다. 승인제이면 Host가 Django 웹에서 참가 신청자를 승인하거나 거절한다.

참가가 확정된 Explorer는 첫 번째 힌트를 확인할 수 있다. 첫 번째 힌트는 공통 힌트이며, 참가 확정자에게만 공개된다. Audience와 미참가자는 힌트 내용을 볼 수 없다.

Explorer는 추가 힌트를 요청할 수 있다. MVP 1차에서는 자동 퀘스트 검증 없이 Host가 Django 웹에서 요청을 확인하고 수동으로 개인 힌트를 제공한다. 추가 힌트는 요청한 Explorer에게만 보인다.

Explorer가 보물을 찾았다고 판단하면 Android 앱에서 발견 신고 메시지와 인증 사진을 제출한다. Host는 Django 웹에서 신고를 검토하고 승인 또는 거절한다. Host가 승인하면 해당 Explorer에게 Treasure Certificate가 발급되고 게임은 자동으로 종료된다.

Audience는 게임에 참가하지 않아도 관전하기 버튼을 통해 게임 진행 상태와 주요 이벤트 로그를 볼 수 있다.

## 2. 전체 흐름

```text
Host 게임 생성
↓
Host 보물 등록
↓
Host 게임 공표
↓
Game Board 노출
↓
Explorer 참가 신청
↓
선착순 자동 확정 또는 Host 승인
↓
첫 번째 힌트 공개
↓
Explorer 힌트 확인
↓
Explorer 추가 힌트 요청
↓
Host 수동 추가 힌트 제공
↓
Explorer 보물 발견 신고
↓
Host 발견 승인
↓
Treasure Certificate 발급
↓
Game 자동 종료
↓
Host가 인증서 사용 완료 처리
```

## 3. Host 시나리오

1. Django 웹에 로그인한다.
2. Host 대시보드에서 새 게임 생성을 선택한다.
3. 게임 정보와 보물 정보를 한 화면에서 입력한다.
4. 게임은 `DRAFT` 상태로 생성된다.
5. Host는 첫 번째 힌트를 등록한다.
6. 준비가 끝나면 게임 공표 버튼을 누른다.
7. 게임 상태가 `ANNOUNCED`로 변경되고 Game Board에 노출된다.
8. 참가 신청자가 들어오면 승인제 게임의 경우 승인/거절한다.
9. 참가자가 1명 이상 확정되면 게임 상태가 `IN_PROGRESS`가 된다.
10. 추가 힌트 요청이 들어오면 요청자에게 개인 힌트를 제공한다.
11. 발견 신고가 들어오면 메시지와 인증 사진을 검토한다.
12. 발견을 승인하면 인증서가 발급되고 게임은 `COMPLETED`가 된다.
13. 필요하면 인증서를 `REDEEMED` 상태로 수동 변경한다.
14. 필요하면 게임 수동 종료 버튼으로 게임을 종료한다.

## 4. Explorer 시나리오

1. Android 앱에서 로그인한다.
2. Game Board에서 공표된 게임 목록을 확인한다.
3. 게임 상세 화면에서 참가하기 버튼을 누른다.
4. 승인제는 승인 대기, 선착순은 조건 충족 시 즉시 확정된다.
5. 참가 확정 후 힌트 목록 화면에서 첫 번째 힌트를 확인한다.
6. 추가 힌트가 필요하면 추가 힌트 요청 화면에서 요청 메시지를 제출한다.
7. Host가 응답하면 개인 힌트를 확인한다.
8. 보물을 발견하면 발견 신고 화면에서 메시지와 인증 사진을 제출한다.
9. Host 승인 후 내 인증서 목록 또는 게임 상세에서 Treasure Certificate를 확인한다.

## 5. Audience 시나리오

1. Android 앱에서 로그인한다.
2. Game Board에서 게임을 선택한다.
3. 게임 상세 화면에서 관전하기 버튼을 누른다.
4. Audience 진행 상태 화면에서 게임 상태, 참가자 수, 발견 여부 등을 확인한다.
5. Audience 이벤트 로그 화면에서 주요 이벤트를 시간순으로 확인한다.

## 6. 확장 시나리오

MVP 2차 이후에는 다음 기능을 확장할 수 있다.

| 확장 기능 | 설명 |
|---|---|
| 직소퍼즐 힌트 | 보물 위치 사진을 조각으로 나누어 단계별 공개 |
| Quiz Quest | 수학 문제나 퀴즈 정답 제출 시 힌트 자동 공개 |
| GPS Quest | 지정 장소 이동, 공원 한 바퀴 돌기 등 위치 기반 퀘스트 |
| Live Map | Audience가 Explorer 위치를 지연/익명 방식으로 관람 |
| Replay | 게임 종료 후 이동 경로와 이벤트를 다시 보기 |

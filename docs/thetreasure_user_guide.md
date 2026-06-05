# theTreasure 사용법

이 문서는 theTreasure 서비스를 처음 사용하는 사람이 Host 웹과 Android 앱을 순서대로 따라 사용할 수 있도록 정리한 사용 설명서이다.

## 1. 서비스 역할

theTreasure는 현실 공간에서 보물찾기 퀘스트를 운영하고 참여하는 서비스이다.

| 역할 | 사용하는 화면 | 하는 일 |
| --- | --- | --- |
| Host | Django Web | 퀘스트 생성, 힌트 관리, 참가 승인, 발견 신고 승인, 인증서 관리 |
| Explorer | Android App | 퀘스트 참가, 힌트 확인, 추가 힌트 요청, 발견 신고, 인증서 확인 |
| Audience | Android App | 퀘스트 진행 상태와 이벤트 관전 |

## 2. Host 웹 시작하기

### 2.1 로그인

1. 브라우저에서 theTreasure 웹에 접속한다.
2. `Login` 화면으로 이동한다.
3. `사용자 이름`과 `비밀번호`를 입력한다.
4. `Login` 버튼을 누른다.
5. 로그인에 성공하면 `Host Dashboard` 화면으로 이동한다.

### 2.2 회원가입

1. 로그인 화면에서 `회원가입` 링크를 누른다.
2. `Signup` 화면에서 계정 정보를 입력한다.
3. 가입을 완료하면 Host 웹을 사용할 수 있다.

## 3. Host Dashboard 사용하기

`Host Dashboard`는 Host가 운영할 일을 한눈에 보는 첫 화면이다.

화면에서 확인할 수 있는 정보:

- `내 퀘스트 수`
- `공표된 퀘스트 수`
- `진행 중 퀘스트 수`
- `승인 대기 참가 신청`
- `추가 힌트 요청`
- `발견 신고`
- `발급 인증서`
- `직소퍼즐 힌트 템플릿`
- `Recent Quests`
- `Recent Event Logs`

주요 버튼:

- `새 퀘스트 만들기`: 새 보물찾기 퀘스트를 만든다.
- `직소퍼즐 힌트 만들기`: 퀘스트에서 보물지도로 사용할 직소퍼즐 힌트 템플릿을 만든다.
- `내 퀘스트 보기`: `My Quests` 화면으로 이동한다.
- `인증서 보기`: `Certificates` 화면으로 이동한다.

## 4. 직소퍼즐 힌트 만들기

퀘스트에서 보물지도를 사용하려면 먼저 `Jigsaw Hints` 화면에서 직소퍼즐 힌트 템플릿을 만들어야 한다.

### 4.1 직소퍼즐 힌트 생성

1. 상단 메뉴에서 `Jigsaw Hints`를 누른다.
2. `Jigsaw Hint Library` 화면에서 `새 직소퍼즐 힌트 만들기` 버튼을 누른다.
3. `새 직소퍼즐 힌트 만들기` 화면에서 다음 정보를 입력한다.
   - `Title`
   - `Original image`
   - `Grid size`
4. 저장 버튼을 누른다.
5. 생성된 템플릿 상세 화면으로 이동한다.

### 4.2 조각 생성

1. `Jigsaw Hint Detail` 화면에서 `조각 생성` 버튼을 누른다.
2. 서버가 원본 이미지를 정사각형으로 자르고, `Grid size`에 맞춰 조각을 만든다.
3. 화면의 `Piece grid` 영역에서 생성된 조각을 확인한다.

### 4.3 힌트 조각 선택 및 확정

1. `Piece grid`에서 첫 힌트로 사용할 조각 하나를 선택한다.
2. `선택 조각 확정` 버튼을 누른다.
3. 상태가 `CONFIRMED · 확정됨`이 되면 퀘스트 생성 시 `보물지도`로 선택할 수 있다.

## 5. 새 퀘스트 만들기

### 5.1 퀘스트 초안 생성

1. `Host Dashboard` 또는 `My Quests` 화면에서 `새 퀘스트 만들기` 버튼을 누른다.
2. `Quest Create` 화면에서 `Quest` 정보를 입력한다.
   - `Title`
   - `Description`
   - `Participation type`
   - `Max explorers`
   - `Audience enabled`
3. `Treasure & Map` 영역에서 다음을 선택하거나 등록한다.
   - `인증서/보상 선택`: `Certificates` 화면에서 미리 만든 보상 정보
   - `보물지도`: 퀘스트 시작 시 첫 번째 힌트로 공개할 보물지도
   - `보물 기준 사진`: 자동 검증에 사용할 Host 전용 기준 사진
   - `기준 사진 메모`
4. `Create Draft` 버튼을 누른다.
5. 퀘스트가 `DRAFT · 작성 중` 상태로 생성된다.

### 5.2 첫 힌트 직접 등록

보물지도를 퀘스트 생성 시 선택하지 않았다면 직접 첫 힌트를 등록할 수 있다.

1. `Quest Detail / Manage` 화면으로 이동한다.
2. `첫 힌트 등록` 버튼을 누른다.
3. `First Hint Create` 화면에서 힌트 정보를 입력한다.
4. `등록` 버튼을 누른다.

## 6. 퀘스트 공표와 참가 승인

### 6.1 퀘스트 공표

1. `My Quests` 화면에서 관리할 퀘스트의 `Manage` 버튼을 누른다.
2. `Quest Detail / Manage` 화면에서 퀘스트 상태를 확인한다.
3. 상태가 `DRAFT · 작성 중`이면 `퀘스트 공표` 버튼을 누른다.
4. 퀘스트 상태가 `ANNOUNCED · 공표됨`으로 바뀐다.
5. 이 상태부터 Explorer가 참가 신청을 할 수 있다.

### 6.2 참가 신청 확인

1. Explorer가 Android 앱에서 참가 신청을 하면 `Quest Detail / Manage` 화면의 `Participants` 섹션에 표시된다.
2. 참가 신청 상태는 `REQUESTED · 요청됨`으로 표시된다.

### 6.3 참가 승인 또는 거절

1. `Participants` 섹션에서 참가 신청자를 확인한다.
2. 참가를 허용하려면 `승인` 버튼을 누른다.
3. 참가를 거절하려면 `거절` 버튼을 누른다.
4. 참가 승인은 퀘스트 상태가 `ANNOUNCED · 공표됨`일 때만 가능하다.

## 7. 퀘스트 시작

퀘스트 시작 조건:

- 퀘스트 상태가 `ANNOUNCED · 공표됨`
- 승인된 참가자가 1명 이상 있음
- 첫 번째 힌트가 등록되어 있음

진행 순서:

1. `Quest Detail / Manage` 화면으로 이동한다.
2. 조건이 충족되면 상단에 `퀘스트 시작` 버튼이 표시된다.
3. `퀘스트 시작` 버튼을 누른다.
4. 퀘스트 상태가 `IN_PROGRESS · 진행 중`으로 바뀐다.
5. 첫 번째 힌트가 공개된다.
6. 직소퍼즐 힌트가 연결되어 있으면 승인된 Explorer에게 첫 퍼즐 조각이 공개된다.

주의:

- 퀘스트 시작 후에는 새로운 참가 신청과 참가 승인이 불가능하다.

## 8. 추가 힌트 요청에 응답하기

Explorer가 Android 앱에서 추가 힌트를 요청하면 Host가 응답할 수 있다.

### 8.1 요청 확인

1. `Host Dashboard`의 `Pending Actions`에서 `추가 힌트 요청`을 확인한다.
2. 또는 `Quest Detail / Manage` 화면의 `Hint Requests` 섹션을 확인한다.
3. 요청 상태가 `REQUESTED · 요청됨`인 항목의 `응답` 버튼을 누른다.

### 8.2 힌트 응답 작성

1. `Hint Response` 화면에서 `Request summary`를 확인한다.
2. `Response text/image form`에 응답 힌트를 작성한다.
   - `Title`
   - `Content text`
   - `Image`
   - `Hint type`
3. 직소퍼즐 템플릿이 연결된 퀘스트가면 `Jigsaw piece selector`가 표시된다.
4. 추가로 공개할 퍼즐 조각이 있으면 조각 하나를 선택한다.
5. 조각 선택은 선택 사항이다.
6. `힌트 보내기` 버튼을 누른다.
7. 응답 힌트가 요청한 Explorer에게 제공된다.
8. 조각을 선택했다면 해당 Explorer에게만 추가 조각이 공개된다.

## 9. 발견 신고 승인과 인증서 발급

### 9.1 발견 신고 확인

1. Explorer가 Android 앱에서 발견 신고를 제출하면 `Quest Detail / Manage` 화면의 `Treasure Claims` 섹션에 표시된다.
2. 신고 상태는 `SUBMITTED · 제출됨`으로 표시된다.
3. 신고 메시지와 인증 사진을 확인한다.

### 9.2 발견 승인 또는 거절

1. 발견을 인정하려면 `승인` 버튼을 누른다.
2. 발견을 인정하지 않으려면 `거절` 버튼을 누른다.
3. 발견을 승인하면 Treasure Certificate가 발급된다.

### 9.3 인증서 확인

1. 상단 메뉴에서 `Certificates`를 누른다.
2. `Certificates` 화면에서 발급된 인증서를 확인한다.
3. 인증서 정보는 다음 항목으로 표시된다.
   - `Code`
   - `Quest`
   - `Treasure`
   - `Owner`
   - `Status`
   - `Issued`
   - `Expires`
   - `Redeemed`

### 9.4 인증서 사용 완료 처리

1. `Certificates` 화면에서 `ISSUED · 발급됨` 상태 인증서를 찾는다.
2. 해당 인증서의 `사용 완료` 버튼을 누른다.
3. 확인 창에서 승인하면 인증서 상태가 `REDEEMED · 사용 완료`로 바뀐다.

## 10. 퀘스트 종료 또는 취소

### 10.1 퀘스트 수동 종료

1. `Quest Detail / Manage` 화면으로 이동한다.
2. 오른쪽 `Actions` 섹션에서 `퀘스트 수동 종료` 버튼을 누른다.
3. 확인 창에서 승인하면 퀘스트가 종료된다.

### 10.2 퀘스트 취소

1. `Quest Detail / Manage` 화면으로 이동한다.
2. 오른쪽 `Actions` 섹션에서 `퀘스트 취소` 버튼을 누른다.
3. 확인 창에서 승인하면 퀘스트 상태가 `CANCELLED · 취소됨`으로 바뀐다.

## 11. Explorer Android 앱 사용하기

### 11.1 로그인

1. Android 앱을 실행한다.
2. `LoginScreen`에서 username과 password를 입력한다.
3. `Login` 버튼을 누른다.
4. 로그인에 성공하면 `GameBoardScreen`으로 이동한다.

### 11.2 퀘스트 목록 보기

1. `GameBoardScreen`에서 공표된 퀘스트 목록을 확인한다.
2. 각 퀘스트 카드에서 다음 정보를 확인한다.
   - 퀘스트 제목
   - 상태 배지
   - 보물 이름
   - Host
   - 참가자 수
   - 참가 방식
   - 관전 가능 여부
3. 퀘스트를 자세히 보려면 `상세 보기` 버튼을 누른다.

### 11.3 퀘스트 참가 신청

1. `GameDetailScreen`으로 이동한다.
2. 아직 참가하지 않은 퀘스트가면 `참가하기` 버튼이 표시된다.
3. `참가하기` 버튼을 누른다.
4. 승인 대기 상태가 되면 Host의 승인을 기다린다.

### 11.4 힌트 보기

1. Host가 참가를 승인하면 `GameDetailScreen`에서 `힌트 보기` 버튼이 표시된다.
2. `힌트 보기` 버튼을 누른다.
3. `HintListScreen`에서 힌트 목록을 확인한다.
4. 직소퍼즐이 있는 퀘스트가면 상단에 `직소퍼즐 힌트판`이 표시된다.
5. 공개된 조각은 이미지로 보인다.
6. 잠긴 조각은 회색 박스와 자물쇠로 표시된다.

### 11.5 추가 힌트 요청

1. `GameDetailScreen`에서 `추가 힌트 요청` 버튼을 누른다.
2. `HintRequestScreen`에서 요청 메시지를 작성한다.
3. `요청 제출` 버튼을 누른다.
4. Host가 응답하면 `HintListScreen`에서 개인 힌트를 확인할 수 있다.
5. Host가 퍼즐 조각을 함께 공개했다면 `직소퍼즐 힌트판`에서 공개 조각 수가 증가한다.

### 11.6 발견 신고

1. 보물을 찾았다고 판단되면 `GameDetailScreen`에서 `발견 신고` 버튼을 누른다.
2. `TreasureClaimScreen`에서 신고 메시지를 입력한다.
3. `인증 사진 선택` 버튼으로 사진을 선택한다.
4. `발견 신고 제출` 버튼을 누른다.
5. Host의 승인을 기다린다.

### 11.7 내 인증서 확인

1. `GameBoardScreen`에서 `Certificates` 버튼을 누른다.
2. `MyCertificatesScreen`에서 발급된 인증서 목록을 확인한다.
3. 인증서를 누르면 `CertificateDetailScreen`으로 이동한다.
4. 인증서 상세에서 다음 정보를 확인한다.
   - certificate code
   - quest title
   - treasure title
   - status
   - issued at
   - expires at
   - usage note

## 12. Audience Android 앱 사용하기

### 12.1 관전 시작

1. `GameDetailScreen`에서 관전 가능한 퀘스트가면 `관전하기` 버튼이 표시된다.
2. `관전하기` 버튼을 누른다.
3. `AudienceStatusScreen`으로 이동한다.

### 12.2 진행 상태 확인

`AudienceStatusScreen`에서 다음 정보를 확인한다.

- 퀘스트 상태
- 참가자 수
- 첫 힌트 공개 여부
- 발견 신고 수
- 인증서 발급 여부
- 완료 시각

### 12.3 이벤트 로그 보기

1. `AudienceStatusScreen`에서 `이벤트 로그 보기` 버튼을 누른다.
2. `AudienceEventsScreen`에서 이벤트 목록을 확인한다.
3. 각 이벤트는 이벤트 타입 배지, 메시지, 생성 시각으로 표시된다.

## 13. Manual 화면 사용하기

Host 웹 상단 메뉴의 `매뉴얼`을 누르면 문서 브라우저를 사용할 수 있다.

사용 순서:

1. 상단 메뉴에서 `매뉴얼`을 누른다.
2. `문서 분류` select에서 문서 번호 또는 분류를 선택한다.
3. `문서` select에서 읽을 문서를 선택한다.
4. `검색` 입력칸에 키워드를 입력하면 문서 내용을 검색할 수 있다.
5. `열기` 버튼을 누르면 선택한 문서가 열린다.
6. 왼쪽 문서 목록을 숨기려면 `목록 접기` 버튼을 누른다.
7. 문서 원문을 새 창으로 보려면 `원문 보기` 버튼을 누른다.

## 14. 권장 운영 순서 요약

실제 퀘스트 운영은 아래 순서를 따르면 된다.

1. Host가 `Login` 화면에서 로그인한다.
2. Host가 `Jigsaw Hint Library`에서 직소퍼즐 힌트를 만든다.
3. Host가 `새 직소퍼즐 힌트 만들기` 화면에서 원본 이미지를 업로드한다.
4. Host가 `Jigsaw Hint Detail`에서 `조각 생성`을 누른다.
5. Host가 조각 하나를 선택하고 `선택 조각 확정`을 누른다.
6. Host가 `Certificates` 화면에서 인증서/보상 정보를 만든다.
7. Host가 `새 퀘스트 만들기` 화면에서 퀘스트 정보, 인증서/보상, 보물지도, 보물 기준 사진을 등록한다.
8. Host가 `Create Draft`를 눌러 퀘스트 초안을 만든다.
9. Host가 `Quest Detail / Manage`에서 `퀘스트 공표`를 누른다.
10. Explorer가 Android 앱에서 로그인한다.
11. Explorer가 `GameBoardScreen`에서 퀘스트를 선택한다.
12. Explorer가 `GameDetailScreen`에서 `참가하기`를 누른다.
13. Host가 `Participants` 섹션에서 `승인`을 누른다.
14. Host가 `퀘스트 시작` 버튼을 누른다.
15. Explorer가 `힌트 보기`를 눌러 첫 힌트와 퍼즐판을 확인한다.
16. Explorer가 `추가 힌트 요청`을 누른다.
17. Host가 `Hint Response` 화면에서 힌트를 작성하고 필요하면 조각을 선택한다.
18. Host가 `힌트 보내기`를 누른다.
19. Explorer가 `HintListScreen`에서 추가 힌트와 추가 공개 조각을 확인한다.
20. Explorer가 보물을 찾으면 `발견 신고`를 누른다.
21. Host가 `Treasure Claims`에서 `승인`을 누른다.
22. Explorer가 `MyCertificatesScreen`에서 인증서를 확인한다.
23. Host가 `Certificates` 화면에서 인증서를 확인하고 필요하면 `사용 완료`를 누른다.

## 15. 상태값 읽는 법

| 상태 | 의미 |
| --- | --- |
| `DRAFT · 작성 중` | 아직 공표되지 않은 퀘스트 또는 템플릿 |
| `ANNOUNCED · 공표됨` | Explorer가 참가 신청할 수 있는 퀘스트 |
| `IN_PROGRESS · 진행 중` | 퀘스트가 시작되어 힌트와 발견 신고가 가능한 상태 |
| `COMPLETED · 종료됨` | 퀘스트가 끝난 상태 |
| `CANCELLED · 취소됨` | 퀘스트가 취소된 상태 |
| `REQUESTED · 요청됨` | 참가 신청 또는 추가 힌트 요청이 접수된 상태 |
| `APPROVED · 승인됨` | 참가 또는 발견 신고가 승인된 상태 |
| `REJECTED · 거절됨` | 요청이 거절된 상태 |
| `PUBLISHED · 공개됨` | 힌트가 공개된 상태 |
| `GENERATED · 조각 생성됨` | 직소퍼즐 조각이 생성된 상태 |
| `CONFIRMED · 확정됨` | 직소퍼즐 힌트가 확정되어 퀘스트에 사용할 수 있는 상태 |
| `ISSUED · 발급됨` | 인증서가 발급된 상태 |
| `REDEEMED · 사용 완료` | 인증서가 사용 완료 처리된 상태 |
| `FIRST_HINT · 첫 조각` | 퀘스트 시작 시 공개된 첫 퍼즐 조각 |
| `EXTRA_HINT · 추가 조각` | 추가 힌트 응답으로 공개된 퍼즐 조각 |

# 02. Terms Definition

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


| 한글 | 영어 | 정의 |
|---|---|---|
| 보물찾기 서비스 | Treasure Hunt Service | Host가 현실 세계에 보물을 숨기고 Explorer가 보물을 찾으며 Audience가 과정을 관람하는 서비스 |
| 게임 | Game | 하나의 보물찾기 이벤트 단위 |
| 게임 보드 | Game Board | 공표된 게임 목록을 보여주는 Android 앱 화면 |
| 주최자 | Host | 게임을 만들고 관리하는 사용자 |
| 탐험가 | Explorer | 게임에 참가하여 보물을 찾는 사용자 |
| 관람자 | Audience | 게임 진행 상태와 이벤트를 관람하는 사용자 |
| 사용자 | User | 서비스에 로그인하는 계정 소유자 |
| 보물 | Treasure | 게임에서 Explorer가 획득할 수 있는 보상 또는 교환권 정보 |
| 인증서 | Treasure Certificate | 보물을 발견한 Explorer에게 발급되는 서버 DB 기반 디지털 증표 |
| 교환권 | Voucher | Treasure의 한 유형으로 금액이나 상품과 교환 가능한 권리 |
| 보물 등록 | Treasure Registration | Host가 게임 생성 시 보물 정보를 입력하는 행위 |
| 게임 생성 | Game Creation | Host가 게임과 보물 정보를 입력하여 DRAFT 게임을 만드는 행위 |
| 게임 공표 | Game Announcement | Host가 DRAFT 게임을 ANNOUNCED 상태로 변경하여 Game Board에 노출하는 행위 |
| 참가 신청 | Join Request | Explorer가 게임에 참가하겠다고 요청하는 행위 |
| 참가 승인 | Join Approval | Host가 승인제 게임에서 Explorer의 참가를 허용하는 행위 |
| 선착순 참가 | First-Come Participation | 정원이 남아 있으면 참가 신청 즉시 참가 확정되는 방식 |
| 승인제 참가 | Approval-Based Participation | Host가 참가 신청을 승인해야 참가가 확정되는 방식 |
| 참가 확정 | Participation Approval | GameParticipation 상태가 APPROVED가 된 상태 |
| 힌트 | Hint | Explorer가 보물 위치를 추론할 수 있도록 제공되는 정보 |
| 첫 번째 힌트 | First Hint | 참가 확정자 전체에게 제공되는 공통 힌트 |
| 추가 힌트 | Extra Hint | Explorer가 요청하고 Host가 수동으로 제공하는 개인 힌트 |
| 공통 힌트 | Global Hint | 참가 확정자 전체에게 공개되는 힌트 |
| 개인 힌트 | Personal Hint | 특정 Explorer에게만 공개되는 힌트 |
| 힌트 요청 | Hint Request | Explorer가 추가 힌트를 요청하는 행위 |
| 힌트 제공 | Hint Response | Host가 HintRequest에 응답하여 개인 힌트를 제공하는 행위 |
| 발견 신고 | Treasure Claim | Explorer가 보물을 찾았다고 메시지와 사진을 제출하는 행위 |
| 인증 사진 | Claim Image | 발견 신고 시 Explorer가 업로드하는 사진 |
| 발견 승인 | Claim Approval | Host가 Explorer의 발견 신고를 공식 인정하는 행위 |
| 발견 거절 | Claim Rejection | Host가 발견 신고를 인정하지 않는 행위 |
| 인증서 발급 | Certificate Issuance | 발견 승인 후 Treasure Certificate를 생성하는 행위 |
| 인증 코드 | Certificate Code | 인증서마다 부여되는 고유 코드 |
| 사용 완료 | Redeemed | Host가 인증서를 사용 완료 처리한 상태 |
| 이벤트 로그 | Game Event Log | 게임 진행 중 발생한 주요 이벤트 기록 |
| 진행 상태 | Game Status | 게임의 현재 상태 |
| 참가 상태 | Participation Status | Explorer 참가 신청의 현재 상태 |
| 힌트 상태 | Hint Status | 힌트의 공개 상태 |
| 발견 신고 상태 | Treasure Claim Status | 발견 신고의 검토 상태 |
| 인증서 상태 | Certificate Status | 인증서의 사용 가능 상태 |
| Django 웹 | Django Web | Host가 게임을 관리하는 웹 화면 |
| Android 앱 | Android App | Explorer와 Audience가 사용하는 Kotlin 앱 |
| API | API | Android 앱과 Django 서버가 통신하는 인터페이스 |
| Token 인증 | Token Authentication | Android 앱이 로그인 후 토큰으로 API를 호출하는 인증 방식 |
| Swagger UI | Swagger UI | DRF API 문서와 테스트 화면 |
| MEDIA_ROOT | MEDIA_ROOT | 업로드 이미지가 저장되는 Django 로컬 파일 저장 위치 |

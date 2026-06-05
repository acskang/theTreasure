# 00. Project Overview

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. 서비스 한 줄 정의

Host가 현실 세계 어딘가에 보물을 숨기고 게임을 공표하면, Explorer는 힌트와 추가 힌트 요청을 통해 보물을 찾고, Audience는 게임 진행 상태와 이벤트 로그를 관람하는 보물찾기 게임 서비스이다.

## 2. 핵심 역할

| 역할 | 영어 | 정의 |
|---|---|---|
| 주최자 | Host | 게임을 만들고, 보물을 등록하고, 게임을 공표하며, 참가 승인, 힌트 제공, 발견 승인, 인증서 사용 완료 처리를 담당한다. |
| 탐험가 | Explorer | Android 앱에서 게임을 보고 참가 신청하며, 힌트를 확인하고, 추가 힌트를 요청하고, 보물 발견 신고를 제출한다. |
| 관람자 | Audience | Android 앱에서 게임 진행 상태와 이벤트 로그를 조회하며 보물찾기 과정을 관람한다. |

## 3. MVP 1차 구현 범위

1. Host가 Django 웹에서 게임 생성
2. Host가 보물 등록
3. Host가 게임 공표
4. Game Board에 공표된 게임 노출
5. Explorer가 Android 앱에서 참가 신청
6. Host가 참가자 승인 또는 선착순 확정
7. Host가 첫 번째 힌트 등록/공개
8. Explorer가 힌트 확인
9. Explorer가 추가 힌트 요청
10. Host가 수동으로 추가 힌트 제공
11. Explorer가 보물 발견 신고 메시지와 인증 사진 제출
12. Host가 발견 승인
13. Treasure Certificate 발급
14. Audience가 게임 진행 상태와 이벤트 로그 조회
15. Host가 Treasure Certificate를 수동으로 사용 완료 처리
16. Host가 게임을 수동 종료하거나 발견 승인 시 자동 종료

## 4. MVP 1차 제외 기능

| 제외 기능 | 처리 방침 |
|---|---|
| GPS 기반 퀘스트 | 확장 기능으로 설계서에만 기록 |
| 실시간 위치 지도 | MVP 1차 제외 |
| WebSocket 실시간 관전 | MVP 1차 제외 |
| 직소퍼즐 자동 생성 힌트 | 확장 기능으로 기록 |
| QR 코드 스캔 검증 | MVP 1차 제외 |
| 블록체인/NFT 인증서 | MVP 1차 제외 |
| Android 앱 내 Host 기능 | MVP 1차 제외 |
| Android 앱 내 회원가입 | MVP 1차 제외 |
| 소셜 로그인 | MVP 1차 제외 |

## 5. 기술 스택

| 영역 | 기술 |
|---|---|
| Backend | Django |
| API | Django REST Framework |
| API Auth | DRF Token Authentication |
| Web Auth | Django 기본 세션 로그인 |
| API Docs | drf-spectacular + Swagger UI |
| DB | sqlite3 |
| Web UI | Django Template + Bootstrap 5 |
| Android | Kotlin + Jetpack Compose |
| Android Network | Retrofit + OkHttp |
| File Upload | Django MEDIA_ROOT 로컬 저장 |

## 6. 디렉토리 구조

```text
theTreasure/
├── manage.py
├── config/
├── games/
├── templates/
├── static/
├── media/
│   ├── hints/
│   └── claims/
├── docs/
└── mobile/
```

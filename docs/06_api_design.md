# 06. API Design

> Project: 보물찾기 Treasure Hunt Service  
> Root Directory: `theTreasure/`  
> Backend: Django Web Framework + Django REST Framework  
> Android: Kotlin + Jetpack Compose  
> DB: sqlite3  
> Python Virtual Environment: `dj5`  
> Docs Location: `theTreasure/docs/*`  
> Android App Location: `theTreasure/mobile/*`


## 1. API 인증

Android 앱은 DRF Token Authentication을 사용한다.

```http
Authorization: Token <token>
```

## 2. API URL 목록

| Method | URL | 설명 |
|---|---|---|
| POST | `/api/auth/login/` | 로그인 및 토큰 발급 |
| GET | `/api/games/` | Game Board 목록 |
| GET | `/api/games/{game_id}/` | 게임 상세 |
| POST | `/api/games/{game_id}/join/` | 참가 신청 |
| GET | `/api/games/{game_id}/my-participation/` | 내 참가 상태 조회 |
| GET | `/api/games/{game_id}/hints/` | 내 힌트 목록 조회 |
| POST | `/api/games/{game_id}/hint-requests/` | 추가 힌트 요청 |
| POST | `/api/games/{game_id}/claims/` | 보물 발견 신고 |
| GET | `/api/certificates/` | 내 인증서 목록 |
| GET | `/api/games/{game_id}/audience/status/` | Audience 진행 상태 |
| GET | `/api/games/{game_id}/audience/events/` | Audience 이벤트 로그 |

## 3. POST /api/auth/login/

### Request

```json
{
  "username": "explorer1",
  "password": "password123"
}
```

### Response

```json
{
  "token": "abcd1234",
  "user": {
    "id": 1,
    "username": "explorer1"
  }
}
```

## 4. GET /api/games/

공표된 게임 목록을 반환한다.

### Response

```json
[
  {
    "id": 1,
    "title": "강남역 보물찾기",
    "description": "강남역 근처의 보물을 찾아보세요.",
    "host_nickname": "host1",
    "treasure_title": "1만원 교환권",
    "status": "ANNOUNCED",
    "participation_type": "FIRST_COME",
    "max_explorers": 10,
    "approved_count": 2,
    "audience_enabled": true,
    "announced_at": "2026-06-04T10:00:00+09:00"
  }
]
```

## 5. GET /api/games/{game_id}/

### Response

```json
{
  "id": 1,
  "title": "강남역 보물찾기",
  "description": "강남역 근처의 보물을 찾아보세요.",
  "host_nickname": "host1",
  "treasure_title": "1만원 교환권",
  "status": "IN_PROGRESS",
  "participation_type": "APPROVAL",
  "max_explorers": 10,
  "approved_count": 4,
  "audience_enabled": true,
  "announced_at": "2026-06-04T10:00:00+09:00",
  "first_hint_published": true,
  "my_participation_status": "APPROVED",
  "my_certificate": null
}
```

## 6. POST /api/games/{game_id}/join/

참가 방식에 따라 처리한다.

- `FIRST_COME`: 정원이 남아 있으면 즉시 `APPROVED`
- `APPROVAL`: `REQUESTED`로 생성

### Response

```json
{
  "participation_id": 10,
  "status": "APPROVED",
  "message": "참가가 확정되었습니다."
}
```

## 7. GET /api/games/{game_id}/my-participation/

### Response

```json
{
  "id": 10,
  "game_id": 1,
  "status": "APPROVED",
  "requested_at": "2026-06-04T10:05:00+09:00",
  "approved_at": "2026-06-04T10:06:00+09:00"
}
```

## 8. GET /api/games/{game_id}/hints/

참가 확정된 Explorer만 접근 가능하다.

반환 범위:

1. 공개된 공통 힌트
2. 내 `target_participation`에 연결된 개인 힌트

### Response

```json
[
  {
    "id": 1,
    "title": "첫 번째 힌트",
    "content_text": "빨간 간판 근처를 찾아보세요.",
    "image_url": "http://server/media/hints/hint1.jpg",
    "hint_type": "TEXT_IMAGE",
    "is_first_hint": true,
    "published_at": "2026-06-04T10:10:00+09:00"
  }
]
```

## 9. POST /api/games/{game_id}/hint-requests/

### Request

```json
{
  "request_message": "추가 힌트를 요청합니다."
}
```

### Response

```json
{
  "id": 3,
  "status": "REQUESTED",
  "request_message": "추가 힌트를 요청합니다.",
  "requested_at": "2026-06-04T10:20:00+09:00"
}
```

## 10. POST /api/games/{game_id}/claims/

Multipart 요청이다.

### Fields

| 필드 | 설명 |
|---|---|
| claim_message | 발견 신고 메시지 |
| claim_image | 인증 사진 파일 |

### Response

```json
{
  "id": 5,
  "status": "SUBMITTED",
  "claim_message": "보물을 찾았습니다.",
  "claim_image_url": "http://server/media/claims/claim1.jpg",
  "created_at": "2026-06-04T10:50:00+09:00"
}
```

## 11. GET /api/certificates/

내 인증서 목록을 반환한다.

### Response

```json
[
  {
    "id": 1,
    "game_title": "강남역 보물찾기",
    "treasure_title": "1만원 교환권",
    "certificate_code": "TH-20260604-ABCD1234",
    "status": "ISSUED",
    "issued_at": "2026-06-04T11:00:00+09:00",
    "expires_at": "2026-06-11T11:00:00+09:00",
    "usage_note": "Host에게 인증 코드를 보여주세요."
  }
]
```

## 12. GET /api/games/{game_id}/audience/status/

### Response

```json
{
  "game_id": 1,
  "title": "강남역 보물찾기",
  "status": "IN_PROGRESS",
  "approved_count": 4,
  "max_explorers": 10,
  "first_hint_published": true,
  "claim_submitted_count": 1,
  "certificate_issued": false,
  "completed_at": null
}
```

## 13. GET /api/games/{game_id}/audience/events/

### Response

```json
[
  {
    "id": 1,
    "event_type": "GAME_ANNOUNCED",
    "message": "게임이 공표되었습니다.",
    "created_at": "2026-06-04T10:00:00+09:00"
  }
]
```

## 14. Swagger

예상 URL:

```text
/api/schema/
/api/docs/
```

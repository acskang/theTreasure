# Android Real Device Test Checklist

## 1. Server Preparation

- [ ] Confirm the server PC and Galaxy phone are connected to the same Wi-Fi network.
- [ ] Confirm the server PC internal IP.

```bash
hostname -I
ip -4 addr show scope global
```

- [ ] Start the Django server on all interfaces.

```bash
python3 manage.py runserver 0.0.0.0:8000
```

- [ ] From the Galaxy phone browser, open:

```text
http://SERVER_IP:8000/
```

Example:

```text
http://192.168.31.211:8000/
```

## 2. Firewall And Port

- [ ] Check Ubuntu ufw status.

```bash
sudo ufw status
```

- [ ] If ufw is active and port 8000 is blocked, allow it for local testing.

```bash
sudo ufw allow 8000/tcp
```

- [ ] Confirm port 8000 is listening while Django is running.

```bash
ss -ltn '( sport = :8000 )'
```

## 3. APK Build And Install

- [ ] Confirm `mobile/local.properties` has the real device BASE_URL.

```text
theTreasureBaseUrl=http://SERVER_IP:8000/
```

- [ ] Build the debug APK.

```bash
cd mobile
./gradlew assembleDebug
```

- [ ] Install the APK on the Galaxy phone.

USB install:

```bash
adb devices
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

File copy install:

- Copy `mobile/app/build/outputs/apk/debug/app-debug.apk` to the phone.
- Open the APK from the phone file manager.
- Allow installation from the selected source if Android asks.

## 4. App Flow Checklist

- [ ] Launch the app.
- [ ] Login with a demo Explorer account.

```text
explorer1 / password
explorer2 / password
```

- [ ] Confirm Game Board loads.
- [ ] Open a game detail screen.
- [ ] Submit a join request.
- [ ] In Host web, login as `host1 / password`.
- [ ] Approve the Explorer participation in Host web.
- [ ] In the app, confirm approved participation.
- [ ] Open the hint list.
- [ ] Confirm the first hint is visible.
- [ ] Submit an extra hint request in the app.
- [ ] In Host web, respond with an extra personal hint.
- [ ] In the app, confirm the extra hint is visible.
- [ ] Submit a treasure claim with a message and image upload.
- [ ] In Host web, approve the treasure claim.
- [ ] In the app, open My Certificates.
- [ ] Confirm the issued certificate is visible.
- [ ] Open Audience status.
- [ ] Confirm game progress status is visible.
- [ ] Open Audience event logs.
- [ ] Confirm event logs are visible.

## 5. Notes

- MVP 1 excludes GPS, live map, WebSocket, QR scan, auto-generated jigsaw hints, and Android Host features.
- For emulator testing, use `http://10.0.2.2:8000/`.
- For real Galaxy phone testing, use `http://SERVER_PC_INTERNAL_IP:8000/`.

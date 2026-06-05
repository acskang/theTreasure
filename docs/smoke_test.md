# Smoke Test

Backend verification commands:

```bash
python manage.py check
python manage.py test
python manage.py create_demo_data
```

Demo users:

```text
host1 / password
explorer1 / password
explorer2 / password
audience1 / password
```

The automated smoke test covers login, Game Board, game detail, join request,
Host approval via service, hint list, extra hint request/response, claim upload,
claim approval, certificate issue, Audience status/events, and certificate redeem.

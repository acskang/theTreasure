#!/usr/bin/env python3
"""Capture key Django web screens for UI audit.

Prerequisites:
- Django dev server is running, for example: python3 manage.py runserver 8000
- Demo login exists, for example: python3 manage.py create_demo_data
- Playwright is installed in the current Python environment.
"""

from pathlib import Path
import os
import sys


BASE_URL = "http://127.0.0.1:8000"
OUTPUT_DIR = Path("docs/ui_audit_screenshots")
USERNAME = "host1"
PASSWORD = "password"
PROJECT_ROOT = Path(__file__).resolve().parents[1]


STATIC_SCREENS = [
    ("home", "/"),
    ("login", "/accounts/login/"),
    ("signup", "/accounts/signup/"),
    ("dashboard", "/host/"),
    ("game_list", "/host/games/"),
    ("game_create", "/host/games/create/"),
    ("jigsaw_library", "/host/jigsaw-hints/"),
    ("jigsaw_create", "/host/jigsaw-hints/create/"),
    ("certificates", "/host/certificates/"),
    ("manual", "/manual/"),
]


def discover_dynamic_screens():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    try:
        import django

        django.setup()
        from games.models import Game, HintRequest, JigsawHintTemplate
    except Exception as exc:
        print(f"Could not discover dynamic screens: {exc}", file=sys.stderr)
        return []

    screens = []
    game = Game.objects.order_by("id").first()
    if game:
        screens.append(("game_detail", f"/host/games/{game.id}/"))
        screens.append(("first_hint_form", f"/host/games/{game.id}/hints/create-first/"))
    template = JigsawHintTemplate.objects.order_by("id").first()
    if template:
        screens.append(("jigsaw_detail", f"/host/jigsaw-hints/{template.id}/"))
    hint_request = HintRequest.objects.order_by("id").first()
    if hint_request:
        screens.append(("hint_response", f"/host/hint-requests/{hint_request.id}/respond/"))
    return screens


def set_theme(page, theme):
    page.evaluate(
        """theme => {
            localStorage.setItem('theme', theme);
            document.documentElement.setAttribute('data-theme', theme);
        }""",
        theme,
    )


def capture(page, name, path, theme, viewport_name="desktop"):
    page.goto(f"{BASE_URL}{path}", wait_until="networkidle")
    set_theme(page, theme)
    page.reload(wait_until="networkidle")
    suffix = "" if viewport_name == "desktop" else f"_{viewport_name}"
    label = "light" if theme == "default" else theme
    page.screenshot(path=OUTPUT_DIR / f"{label}_{name}{suffix}.png", full_page=True)


def main():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright is not installed. Install it to capture screenshots.", file=sys.stderr)
        return 2

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    screens = STATIC_SCREENS + discover_dynamic_screens()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1100})
        for theme in ["default", "dark"]:
            capture(page, "login", "/accounts/login/", theme)

        page.goto(f"{BASE_URL}/accounts/login/", wait_until="networkidle")
        page.fill('input[name="username"]', USERNAME)
        page.fill('input[name="password"]', PASSWORD)
        page.click('button[type="submit"]')
        page.wait_for_load_state("networkidle")

        for theme in ["default", "dark"]:
            for name, path in screens:
                capture(page, name, path, theme)

        mobile_page = browser.new_page(viewport={"width": 390, "height": 900}, is_mobile=True)
        mobile_page.goto(f"{BASE_URL}/accounts/login/", wait_until="networkidle")
        mobile_page.fill('input[name="username"]', USERNAME)
        mobile_page.fill('input[name="password"]', PASSWORD)
        mobile_page.click('button[type="submit"]')
        mobile_page.wait_for_load_state("networkidle")
        for theme in ["default", "dark"]:
            for name, path in [("game_list", "/host/games/"), ("dashboard", "/host/")]:
                capture(mobile_page, name, path, theme, viewport_name="mobile")

        browser.close()
    print(f"Saved screenshots to {OUTPUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

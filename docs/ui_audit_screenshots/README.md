# UI Audit Screenshots

Run the optional capture helper after starting the Django development server:

```bash
python3 manage.py create_demo_data
python3 manage.py runserver 8000
python3 scripts/capture_ui_screenshots.py
```

The script captures both light (`html[data-theme="default"]`) and dark (`html[data-theme="dark"]`) variants.

It discovers the first available Game, Jigsaw template, and HintRequest from the database and captures the corresponding detail screens when they exist. Mobile screenshots are captured for Dashboard and My Games.

Screenshots are saved in this directory with names such as:

```text
light_dashboard.png
dark_dashboard.png
light_game_list_mobile.png
dark_game_list_mobile.png
```

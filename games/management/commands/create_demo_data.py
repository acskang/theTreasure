from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from games.models import Game, Hint, Treasure
from games.services import announce_game


class Command(BaseCommand):
    help = "Create demo users and a sample treasure hunt game."

    def handle(self, *args, **options):
        users = {}
        for username in ["host1", "explorer1", "explorer2", "audience1"]:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password("password")
                user.save()
            users[username] = user

        treasure, _ = Treasure.objects.get_or_create(
            title="1만원 교환권",
            defaults={
                "description": "보물 발견자에게 제공되는 1만원 교환권",
                "estimated_value": 10000,
                "expires_days": 7,
            },
        )
        game, created = Game.objects.get_or_create(
            title="강남역 보물찾기",
            defaults={
                "host": users["host1"],
                "treasure": treasure,
                "description": "강남역 근처의 보물을 찾아보세요.",
                "participation_type": Game.ParticipationType.APPROVAL,
                "max_explorers": 5,
                "audience_enabled": True,
            },
        )
        Hint.objects.get_or_create(
            game=game,
            is_first_hint=True,
            defaults={
                "created_by": users["host1"],
                "title": "첫 번째 힌트",
                "content_text": "빨간 간판 근처를 찾아보세요.",
                "hint_type": Hint.HintType.TEXT,
                "status": Hint.Status.PUBLISHED,
            },
        )
        if game.status == Game.Status.DRAFT:
            announce_game(game, users["host1"])

        self.stdout.write(self.style.SUCCESS("Demo data created. Users use password: password"))

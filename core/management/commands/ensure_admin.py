""".env dagi ADMIN_USERNAME / ADMIN_PASSWORD bilan admin yaratadi (bo'lmasa).

Mavjud foydalanuvchining paroli o'zgartirilmaydi: parolni admin panel orqali almashtirsangiz, u saqlanib qoladi.
"""
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Admin foydalanuvchini yaratadi"

    def handle(self, *args, **opts):
        username = os.environ.get("ADMIN_USERNAME", "").strip()
        password = os.environ.get("ADMIN_PASSWORD", "")
        if not username or not password:
            self.stdout.write("ADMIN_USERNAME / ADMIN_PASSWORD .env da yo'q, o'tkazib yuborildi.")
            return
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            self.stdout.write(f"Admin bor: {username}")
            return
        User.objects.create_superuser(username=username, email="", password=password)
        self.stdout.write(self.style.SUCCESS(f"Admin yaratildi: {username}"))

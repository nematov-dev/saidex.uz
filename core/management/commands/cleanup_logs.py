"""Eski chat yozuvlari va kesh/blok yozuvlarini tozalaydi (konteyner har ishga tushganda)."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import ChatLog, Visit


class Command(BaseCommand):
    help = "90 kundan eski ChatLog va 30 kundan eski kirish urinishlarini o'chiradi"

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=90)

    def handle(self, *args, days, **opts):
        n, _ = ChatLog.objects.filter(created_at__lt=timezone.now() - timedelta(days=days)).delete()
        Visit.objects.filter(created_at__lt=timezone.now() - timedelta(days=365)).delete()
        m = 0
        try:
            from axes.models import AccessLog

            m, _ = AccessLog.objects.filter(attempt_time__lt=timezone.now() - timedelta(days=30)).delete()
        except Exception:  # axes o'rnatilmagan bo'lsa
            pass
        self.stdout.write(f"Tozalandi: {n} ta chat yozuvi, {m} ta kirish yozuvi")

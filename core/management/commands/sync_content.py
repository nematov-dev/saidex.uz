"""Dizayndan kelgan yangi matnlarni admin panelga qo'shadi (mavjudlarini o'zgartirmaydi).

    python manage.py sync_content
"""
from django.core.management.base import BaseCommand

from core.content_sync import sync


class Command(BaseCommand):
    help = "texts.json dagi yangi matnlarni bazaga qo'shadi"

    def handle(self, *args, **opts):
        sync(verbose=True)

"""PostgreSQL bazasi yo'q bo'lsa yaratadi (run.bat migrate dan oldin chaqiradi)."""
import sys

from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "PostgreSQL bazasini tekshiradi va kerak bo'lsa yaratadi"

    def handle(self, *args, **opts):
        db = settings.DATABASES["default"]
        if "postgresql" not in db["ENGINE"]:
            self.stdout.write("PostgreSQL sozlanmagan (.env da POSTGRES_DB yo'q), SQLite ishlatiladi.")
            return
        import psycopg
        from psycopg import sql

        try:
            conn = psycopg.connect(dbname="postgres", user=db["USER"], password=db["PASSWORD"], host=db["HOST"], port=db["PORT"], autocommit=True)
        except psycopg.OperationalError as e:
            msg = str(e)
            if "password" in msg.lower() or "парол" in msg.lower():
                self.stderr.write(f"PostgreSQL paroli noto'g'ri. .env faylidagi POSTGRES_PASSWORD ni tekshiring (foydalanuvchi: {db['USER']}).")
            else:
                self.stderr.write(f"PostgreSQL ga ulanib bo'lmadi ({db['HOST']}:{db['PORT']}). PostgreSQL xizmati ishlayotganini tekshiring.\n{msg}")
            sys.exit(1)
        with conn:
            exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", [db["NAME"]]).fetchone()
            if exists:
                self.stdout.write(f"Baza bor: {db['NAME']}")
            else:
                conn.execute(sql.SQL("CREATE DATABASE {} ENCODING 'UTF8' TEMPLATE template0").format(sql.Identifier(db["NAME"])))
                self.stdout.write(self.style.SUCCESS(f"Baza yaratildi: {db['NAME']}"))

#!/bin/sh
# Konteyner ishga tushganda: bazani kutish, migratsiya, admin yaratish
set -e

echo "PostgreSQL kutilmoqda..."
python - <<'PY'
import os, time, psycopg
for i in range(60):
    try:
        psycopg.connect(dbname=os.environ["POSTGRES_DB"], user=os.environ.get("POSTGRES_USER", "postgres"),
                        password=os.environ.get("POSTGRES_PASSWORD", ""), host=os.environ.get("POSTGRES_HOST", "db"),
                        port=os.environ.get("POSTGRES_PORT", "5432")).close()
        break
    except psycopg.OperationalError:
        time.sleep(1)
else:
    raise SystemExit("PostgreSQL ga ulanib bo'lmadi")
PY

python manage.py migrate --noinput
python manage.py createcachetable
python manage.py cleanup_logs || true
python manage.py ensure_admin

exec "$@"

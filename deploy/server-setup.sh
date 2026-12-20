#!/usr/bin/env bash
# One-shot server deploy for Saidex.
# Usage (on the server, inside the repo folder):
#   git pull && ADMIN_USER='login' ADMIN_PASS='admin-password' bash deploy/server-setup.sh
# Database password, SECRET_KEY and a secret ADMIN_URL are generated into .env.
set -euo pipefail
cd "$(dirname "$0")/.."

: "${ADMIN_USER:?Set ADMIN_USER (admin login, do not publish it)}"
: "${ADMIN_PASS:?Set ADMIN_PASS (strong admin password)}"
DOMAIN="${DOMAIN:-saidex.uz}"

echo "==> Docker"
if ! docker compose version >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sh
fi
docker compose version

IP="$(curl -4 -s ifconfig.me || hostname -I | awk '{print $1}')"
echo "==> Server IP: $IP"

if [ ! -f .env ]; then
  echo "==> Creating .env"
  SECRET="$(openssl rand -base64 48 | tr -d '\n/+=')"
  DBPASS="$(openssl rand -base64 32 | tr -d '\n/+=')"
  PANEL="panel-$(openssl rand -hex 4)"
  cat > .env <<EOF
DOMAIN=$DOMAIN
DEBUG=False
SECRET_KEY=$SECRET
ALLOWED_HOSTS=$DOMAIN,www.$DOMAIN,127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=https://$DOMAIN,https://www.$DOMAIN
POSTGRES_DB=saidex
POSTGRES_USER=saidex
POSTGRES_PASSWORD=$DBPASS
ADMIN_URL=$PANEL
ADMIN_USERNAME=$ADMIN_USER
ADMIN_PASSWORD=$ADMIN_PASS
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
EOF
  chmod 600 .env
else
  echo "==> .env already exists, keeping it"
fi

echo "==> Ports 80/443"
BUSY="$(ss -tlnp | grep -E ':(80|443) ' || true)"
echo "${BUSY:-free}"

if [ -n "$BUSY" ] && ! echo "$BUSY" | grep -q docker-proxy; then
  echo "==> 80/443 taken by another server: running behind it on 127.0.0.1:8010"
  cat > docker-compose.override.yml <<'EOF'
services:
  caddy:
    profiles: ["off"]
  web:
    ports:
      - "127.0.0.1:8010:8000"
EOF
  docker compose up -d --build
  MEDIA="$(docker volume inspect -f '{{.Mountpoint}}' "$(basename "$PWD" | tr -d '.' | tr 'A-Z' 'a-z')_media" 2>/dev/null || true)"
  if command -v nginx >/dev/null 2>&1; then
    CONF=/etc/nginx/sites-available/$DOMAIN
    MEDIA_LOC=""
    [ -n "$MEDIA" ] && MEDIA_LOC="location /media/ { alias $MEDIA/; }"
    cat > "$CONF" <<EOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;
    client_max_body_size 20M;
    $MEDIA_LOC
    location / {
        proxy_pass http://127.0.0.1:8010;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
EOF
    ln -sf "$CONF" /etc/nginx/sites-enabled/$DOMAIN
    nginx -t && systemctl reload nginx
    if command -v certbot >/dev/null 2>&1; then
      certbot --nginx -d "$DOMAIN" -d "www.$DOMAIN" --non-interactive --agree-tos \
        --register-unsafely-without-email --redirect || echo "!! certbot failed (DNS not pointed yet?)"
    else
      echo "!! certbot not installed: apt install -y certbot python3-certbot-nginx"
    fi
  else
    echo "!! Ports busy but nginx not found: check what holds 80/443 (above)."
  fi
else
  docker compose up -d --build
fi

echo "==> Status"
sleep 8
docker compose ps
docker compose logs --tail 40 web
echo "==> DNS for $DOMAIN: $(getent hosts $DOMAIN | awk '{print $1}' | head -1) (server: $IP)"

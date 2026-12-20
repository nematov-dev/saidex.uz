#!/usr/bin/env bash
# saidex.uz serverini himoyalash (root sifatida, repo papkasida). Qayta ishga tushirsa ham xavfsiz.
#   KEY_OK=1 bash deploy/harden-server.sh
# KEY_OK=1: SSH kalit bilan kirish ishlashi oldindan tekshirilganini bildiradi (parol o'chiriladi).
# Ixtiyoriy /root/.saidex-admin.env (NEW_ADMIN_USER, NEW_ADMIN_PASS, NEW_ADMIN_URL): admin login,
# parol va panel manzilini almashtiradi, keyin o'chiriladi.
set -euo pipefail
cd "$(dirname "$0")/.."
DOMAIN="${DOMAIN:-saidex.uz}"
STAMP="$(date +%Y%m%d%H%M%S)"
export DEBIAN_FRONTEND=noninteractive
log() { echo "==> $*"; }
die() { echo "!! $*" >&2; exit 1; }

[ "${KEY_OK:-}" = 1 ] || die "SSH kalit bilan kirishni tekshirib, KEY_OK=1 bilan ishga tushiring"
[ -s /root/.ssh/authorized_keys ] || die "/root/.ssh/authorized_keys bo'sh: parol o'chirilmaydi"
[ -f .env ] || die ".env topilmadi"

# ---------- 1. SSH: faqat kalit bilan ----------
log "SSH"
SSH_PORT="$(sshd -T 2>/dev/null | awk '/^port /{print $2; exit}')"; SSH_PORT="${SSH_PORT:-22}"
grep -qE '^[[:space:]]*Include[[:space:]]+/etc/ssh/sshd_config\.d' /etc/ssh/sshd_config || die "sshd_config da sshd_config.d Include yo'q"
mkdir -p /etc/ssh/sshd_config.d
HARD=/etc/ssh/sshd_config.d/00-saidex-hardening.conf
cat > "$HARD" <<EOF
# deploy/harden-server.sh: faqat SSH kalit bilan kirish
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
MaxAuthTries 4
EOF
if ! sshd -t; then rm -f "$HARD"; die "sshd sozlamasi xato, o'zgarish qaytarildi"; fi
EFF="$(sshd -T | grep -E '^(passwordauthentication|permitrootlogin|kbdinteractiveauthentication) ')"
echo "$EFF"
echo "$EFF" | grep -qx 'passwordauthentication no' || { rm -f "$HARD"; die "PasswordAuthentication boshqa faylda yoqilgan, o'zgarish qaytarildi"; }
systemctl reload ssh 2>/dev/null || systemctl reload sshd

# ---------- 2. fail2ban ----------
log "fail2ban"
command -v fail2ban-server >/dev/null || { apt-get update -qq; apt-get install -y -qq fail2ban >/dev/null; }
BACKEND=auto; [ -f /var/log/auth.log ] || BACKEND=systemd
cat > /etc/fail2ban/jail.d/saidex.local <<EOF
[sshd]
enabled = true
port = $SSH_PORT
backend = $BACKEND
maxretry = 5
findtime = 10m
bantime = 1h
EOF
systemctl enable fail2ban >/dev/null 2>&1 || true
systemctl restart fail2ban
sleep 2
fail2ban-client status sshd | sed -n '1,4p' || true

# ---------- 3. Firewall (ufw) ----------
log "Firewall"
command -v ufw >/dev/null || { apt-get update -qq; apt-get install -y -qq ufw >/dev/null; }
# Hozir tashqaridan ochiq boshqa portlar (docker o'zi boshqaradigan portlardan tashqari): yopilmaydi, ro'yxatda chiqadi
EXTRA="$(ss -H -tlnp | grep -v docker-proxy | awk '{print $4}' | grep -vE '^(127\.|\[::1\]|::1)' | grep -v '%lo' \
  | sed -E 's/.*:([0-9]+)$/\1/' | sort -un | grep -vxE "$SSH_PORT|80|443" || true)"
ufw default deny incoming >/dev/null
ufw default allow outgoing >/dev/null
ufw allow "$SSH_PORT/tcp" >/dev/null
ufw allow 80/tcp >/dev/null
ufw allow 443/tcp >/dev/null
for p in $EXTRA; do [ "$p" = "-" ] || ufw allow "$p/tcp" >/dev/null; done
ufw --force enable >/dev/null
[ -n "$EXTRA" ] || EXTRA="-"
echo "Qo'shimcha ochiq qoldirilgan portlar: $EXTRA"
ufw status | sed -n '1,20p'

# ---------- 4. nginx: faqat Cloudflare orqali ----------
log "nginx + Cloudflare"
SITE="/etc/nginx/sites-available/$DOMAIN"
[ -f "$SITE" ] || die "$SITE topilmadi"
grep -qE 'include[[:space:]]+/etc/nginx/conf\.d/\*\.conf' /etc/nginx/nginx.conf || die "nginx.conf conf.d ni o'qimaydi"
CF4="$(curl -fsS --max-time 20 https://www.cloudflare.com/ips-v4)"; CF6="$(curl -fsS --max-time 20 https://www.cloudflare.com/ips-v6)"
[ -n "$CF4" ] && [ -n "$CF6" ] || die "Cloudflare IP ro'yxati olinmadi"
CFCONF=/etc/nginx/conf.d/saidex-cloudflare.conf
cp "$SITE" "/root/nginx-$DOMAIN.bak.$STAMP"
{
  echo "# deploy/harden-server.sh: Cloudflare IP manzillari"
  if ! grep -rqs --exclude="$(basename "$CFCONF")" 'real_ip_header' /etc/nginx/; then
    for r in $CF4 $CF6; do echo "set_real_ip_from $r;"; done
    echo "real_ip_header CF-Connecting-IP;"
  fi
  echo 'geo $realip_remote_addr $saidex_via_cf {'
  echo '    default 0;'
  echo '    127.0.0.1 1;'
  for r in $CF4 $CF6; do echo "    $r 1;"; done
  echo '}'
} > "$CFCONF"
python3 - "$SITE" "$DOMAIN" <<'PY'
import re, sys
path, domain = sys.argv[1], sys.argv[2]
s = open(path).read()
guard = "    if ($saidex_via_cf = 0) { return 444; }  # saidex: faqat Cloudflare orqali\n"
out = []
for line in s.splitlines(keepends=True):
    out.append(line)
    if re.match(r"\s*server_name\s+.*\b" + re.escape(domain) + r"\b", line) and guard not in s:
        out.append(guard)
open(path, "w").write("".join(out))
PY
grep -q 'X-Real-IP' "$SITE" || echo "!! $SITE da X-Real-IP sarlavhasi yo'q"
if ! nginx -t; then
  cp "/root/nginx-$DOMAIN.bak.$STAMP" "$SITE"; rm -f "$CFCONF"
  die "nginx sozlamasi xato, o'zgarish qaytarildi"
fi
systemctl reload nginx
grep -c 'saidex_via_cf' "$SITE" | sed 's/^/Cloudflare tekshiruvi qo'"'"'shilgan bloklar: /'

# ---------- 5. .env ----------
log ".env"
cp .env "/root/saidex-env.bak.$STAMP"; chmod 600 "/root/saidex-env.bak.$STAMP"
OLD_ADMIN_USER="$(grep -E '^ADMIN_USERNAME=' .env | head -1 | cut -d= -f2- || true)"
setenv() { if grep -qE "^$1=" .env; then sed -i "s|^$1=.*|$1=$2|" .env; else echo "$1=$2" >> .env; fi; }
setenv ALLOWED_HOSTS "$DOMAIN,www.$DOMAIN,127.0.0.1,localhost"
sed -i '/^ADMIN_PASSWORD=/d' .env
ADMIN_FILE=/root/.saidex-admin.env
if [ -f "$ADMIN_FILE" ]; then
  # shellcheck disable=SC1090
  . "$ADMIN_FILE"
  [ -n "${NEW_ADMIN_USER:-}" ] && [ -n "${NEW_ADMIN_PASS:-}" ] && [ -n "${NEW_ADMIN_URL:-}" ] || die "$ADMIN_FILE to'liq emas"
  setenv ADMIN_URL "$NEW_ADMIN_URL"
  setenv ADMIN_USERNAME "$NEW_ADMIN_USER"
fi
chmod 600 .env

# ---------- 6. Yangi kodni ishga tushirish ----------
log "docker compose up"
docker compose up -d --build
for i in $(seq 1 40); do
  CODE="$(curl -s -o /dev/null -w '%{http_code}' -H "Host: $DOMAIN" -H 'X-Forwarded-Proto: https' http://127.0.0.1:8010/ || true)"
  [ "$CODE" = 200 ] && break; sleep 3
done
echo "Sayt (ichkaridan): $CODE"
[ "$CODE" = 200 ] || { docker compose logs --tail 60 web; die "sayt ishga tushmadi"; }

# ---------- 7. Admin login va parol ----------
if [ -f "$ADMIN_FILE" ]; then
  log "Admin"
  TMP="$(mktemp /root/.saidex-admin-XXXX.py)"; chmod 600 "$TMP"
  python3 - "$TMP" "$NEW_ADMIN_USER" "$NEW_ADMIN_PASS" "$OLD_ADMIN_USER" <<'PY'
import sys
tmp, new, pw, old = sys.argv[1:5]
code = f'''
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
U = get_user_model()
new, pw, old = {new!r}, {pw!r}, {old!r}
u = U.objects.filter(username=new).first() or (old and U.objects.filter(username=old).first()) or U.objects.filter(is_superuser=True).order_by("id").first()
if u is None:
    u = U(username=new)
u.username = new
u.is_staff = u.is_superuser = u.is_active = True
u.set_password(pw)
u.save()
Session.objects.all().delete()
try:
    from axes.models import AccessAttempt
    AccessAttempt.objects.all().delete()
except Exception:
    pass
print("ADMIN_OK superusers:", U.objects.filter(is_superuser=True).count())
'''
open(tmp, "w").write(code)
PY
  docker compose exec -T web python manage.py shell < "$TMP"
  rm -f "$TMP" "$ADMIN_FILE"
fi
rm -f "/root/saidex-env.bak.$STAMP"

log "Tayyor"
echo "SSH: $(sshd -T | grep -E '^passwordauthentication ')"
echo "Firewall: $(ufw status | head -1)"
echo "fail2ban: $(systemctl is-active fail2ban)"

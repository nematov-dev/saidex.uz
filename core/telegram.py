import json
import logging
import threading
import urllib.request

from django.conf import settings

log = logging.getLogger(__name__)


def _send(lead_id, text):
    from .models import Lead

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    body = json.dumps({"chat_id": settings.TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            ok = json.loads(r.read()).get("ok", False)
    except Exception as e:  # tarmoq xatosi saytni to'xtatmasligi kerak
        log.warning("Telegram xabari yuborilmadi: %s", e)
        ok = False
    if ok:
        Lead.objects.filter(pk=lead_id).update(telegram_sent=True)


def notify_lead(lead):
    if not (settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID):
        return
    from html import escape as e

    lines = [
        "🆕 <b>Saytdan yangi ariza</b>",
        f"👤 {e(lead.name)}",
        f"📞 {e(lead.contact)}",
    ]
    if lead.company:
        lines.append(f"🏢 {e(lead.company)}")
    if lead.service:
        lines.append(f"🧩 {e(lead.service)}")
    if lead.message:
        lines.append(f"💬 {e(lead.message)}")
    lines.append(f"🌐 {lead.lang.upper()}")
    threading.Thread(target=_send, args=(lead.pk, "\n".join(lines)), daemon=True).start()

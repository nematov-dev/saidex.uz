import json
import re

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.core.cache import cache
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import translation
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from . import texts
from .models import ChatLog, Lead, SiteSettings
from .telegram import notify_lead


def _lang():
    lang = translation.get_language() or "uz"
    return lang if lang in texts.LANGS else "uz"


def lang_urls():
    urls = {}
    for code in texts.LANGS:
        with translation.override(code):
            urls[code] = reverse("index")
    return urls


def index(request):
    lang = _lang()
    data = texts.build()
    site = data["site"]
    urls = lang_urls()
    ctx = {
        "lang": lang,
        "L": data["T"][lang],
        "site": site,
        "contacts": [c for c in data["contacts"] if c.show_in_contact],
        "footer_contacts": [c for c in data["contacts"] if c.show_in_footer],
        "flags": data["flags"],
        "lang_urls": urls,
        "abs_urls": {k: request.build_absolute_uri(v) for k, v in urls.items()},
        "bootstrap": {
            "lang": lang,
            "langUrls": urls,
            "static": settings.STATIC_URL,
            "api": {"lead": reverse("api_lead"), "chat": reverse("api_chat")},
            "media": data["media"],
            **data["flags"],
        },
        "T": data["T"],
    }
    return render(request, "core/index.html", ctx)


def _client_ip(request):
    fwd = request.META.get("HTTP_X_FORWARDED_FOR")
    return (fwd.split(",")[0].strip() if fwd else request.META.get("REMOTE_ADDR")) or None


def _rate_limited(request, scope, limit, seconds):
    key = f"rl:{scope}:{_client_ip(request)}"
    n = cache.get(key, 0)
    if n >= limit:
        return True
    cache.set(key, n + 1, seconds)
    return False


def _payload(request):
    if request.content_type == "application/json":
        try:
            return json.loads(request.body or b"{}")
        except ValueError:
            return {}
    return request.POST


@csrf_exempt  # ochiq forma: himoya honeypot + so'rovlar chegarasi bilan
@require_POST
def api_lead(request):
    d = _payload(request)
    if d.get("website"):  # honeypot: odam ko'rmaydigan maydon, botlar to'ldiradi
        return JsonResponse({"ok": True})
    name = str(d.get("name", "")).strip()[:120]
    contact = str(d.get("contact", "")).strip()[:120]
    if not name or not contact:
        return JsonResponse({"ok": False, "error": "required"}, status=400)
    if _rate_limited(request, "lead", 5, 600):
        return JsonResponse({"ok": False, "error": "rate"}, status=429)
    lang = str(d.get("lang", "")) if d.get("lang") in texts.LANGS else _lang()
    lead = Lead.objects.create(
        name=name,
        contact=contact,
        company=str(d.get("company", "")).strip()[:200],
        service=str(d.get("service", "")).strip()[:200],
        message=str(d.get("message", "")).strip()[:4000],
        lang=lang,
        ip=_client_ip(request),
    )
    notify_lead(lead)
    return JsonResponse({"ok": True})


INTENTS = [
    ("price", "cons", r"narx|цен|стоим|price|cost|qancha|сколько"),
    ("visit", "visit", r"3d|ofis|офис|office|tashrif"),
    ("cons", "cons", r"konsult|консульт|consult|ariza|заявк|aloqa|контакт|contact|bog'lan|tel"),
    ("prod", "prod", r"crm|ombor|склад|kassa|касс|pos|inventory|tayyor|готов|ready|mahsulot|продукт|product"),
    ("dev", "cons", r"sayt|сайт|web|bot|бот|integr|интегр|ilova|прилож|app"),
]


def detect_intent(q, show_products):
    q = q.lower()
    for key, go, rx in INTENTS:
        if re.search(rx, q):
            if key == "prod" and not show_products:
                return "dev", "cons"
            return key, go
    return "def", "cons"


@csrf_exempt
@require_POST
def api_chat(request):
    d = _payload(request)
    q = str(d.get("q", "")).strip()[:500]
    lang = d.get("lang") if d.get("lang") in texts.LANGS else _lang()
    if not q:
        return JsonResponse({"ok": False}, status=400)
    key, go = detect_intent(q, SiteSettings.load().show_products)
    if not _rate_limited(request, "chat", 60, 600):
        ChatLog.objects.create(question=q, intent=key, lang=lang)
    return JsonResponse({"ok": True, "key": key, "go": go, "text": texts.build()["T"][lang]["bot"]["a"].get(key, "")})


@require_GET
def robots_txt(request):
    lines = ["User-agent: *", f"Disallow: /{settings.ADMIN_URL}/", "Disallow: /api/", f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


class HomeSitemap(Sitemap):
    i18n = True
    alternates = True
    x_default = True
    changefreq = "weekly"
    priority = 1.0

    def items(self):
        return ["index"]

    def location(self, item):
        return reverse(item)


def csrf_failure(request, reason=""):
    """CSRF xatosi bo'lsa tushunarli sahifa (odatda eski sahifa yoki boshqa manzil sababli)."""
    return render(request, "core/csrf_failure.html", {"reason": reason, "debug": settings.DEBUG}, status=403)

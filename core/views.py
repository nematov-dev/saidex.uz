import json
import re
import time

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.core.cache import cache
from django.db import DatabaseError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import translation
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from . import ai, analytics, texts
from .models import ChatLog, Lead, SiteSettings, SiteText
from .netutil import client_ip
from .telegram import notify_lead


def _lang():
    lang = translation.get_language() or "uz"
    return lang if lang in texts.LANGS else "uz"


def absolute(request, path="/"):
    """Rasmiy manzil: serverda doim SITE_URL, sayt qaysi host bilan ochilganidan qat'i nazar."""
    return settings.SITE_URL + path if settings.SITE_URL else request.build_absolute_uri(path)


def lang_urls():
    urls = {}
    for code in texts.LANGS:
        with translation.override(code):
            urls[code] = reverse("index")
    return urls


# Odamlar qidiradigan yozilishlar; oxirgisi domen (Google sayt nomi uchun shuni tavsiya qiladi)
BRAND_NAMES = ["Saidex IT", "Сайдекс", "saidex.uz"]
OG_LOCALES = {"uz": "uz_UZ", "ru": "ru_RU", "en": "en_US"}


def seo_jsonld(request, L, data, abs_urls, lang):
    """Google uchun tuzilgan ma'lumot: tashkilot, xizmatlar va sayt (JSON-LD)."""
    base = absolute(request)
    logo = absolute(request, settings.STATIC_URL + "img/favicon-180.png")
    same = [c.href for c in data["contacts"] if c.href.startswith("http")]
    services = [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": t, "description": d}}
                for t, d in (L.get("dev", {}).get("items") or [])]
    services += [{"@type": "Offer", "price": p["amount"], "priceCurrency": "USD",
                  "itemOffered": {"@type": "Service", "name": p["name"], "description": p["tag"]}} for p in L["plans"]["items"]]
    org = {
        "@type": ["Organization", "ProfessionalService"], "@id": base + "#org", "name": "Saidex", "alternateName": BRAND_NAMES,
        "url": base, "logo": logo, "image": absolute(request, settings.STATIC_URL + "img/og.png"),
        "description": L["meta"]["desc"], "keywords": L["meta"].get("kw", ""),
        "address": {"@type": "PostalAddress", "addressLocality": "Tashkent", "addressCountry": "UZ"},
        "areaServed": {"@type": "Country", "name": "Uzbekistan"},
        "knowsAbout": [k.strip() for k in L["meta"].get("kw", "").split(",")[2:14] if k.strip()],
    }
    phone = next((c.href[4:] for c in data["contacts"] if c.href.startswith("tel:")), "")
    if phone:
        org["telephone"] = phone
    if same:
        org["sameAs"] = same
    if services:
        org["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": L.get("dev", {}).get("h", "Services"), "itemListElement": services}
    site = {"@type": "WebSite", "@id": base + "#site", "url": base, "name": "Saidex", "alternateName": BRAND_NAMES, "inLanguage": ["uz", "ru", "en"], "publisher": {"@id": base + "#org"}}
    page = {"@type": "WebPage", "url": abs_urls[lang], "name": L["meta"]["title"], "description": L["meta"]["desc"],
            "inLanguage": lang, "isPartOf": {"@id": base + "#site"}, "about": {"@id": base + "#org"}}
    out = json.dumps({"@context": "https://schema.org", "@graph": [org, site, page]}, ensure_ascii=False)
    return out.replace("<", "\\u003c")


def index(request):
    lang = _lang()
    data = texts.build()
    site, promo = data["site"], data["promo"]
    urls = lang_urls()
    ctx = {
        "lang": lang,
        "L": data["T"][lang],
        "site": site,
        "contacts": [c for c in data["contacts"] if c.show_in_contact],
        "footer_contacts": [c for c in data["contacts"] if c.show_in_footer],
        "flags": data["flags"],
        "lang_urls": urls,
        "abs_urls": {k: absolute(request, v) for k, v in urls.items()},
        "site_url": absolute(request, ""),
        "works": [{"cat": p[0], "title": p[1], "desc": p[2], "img": m["img"]} for p, m in zip(data["T"][lang]["work"].get("items") or [], data["media"]["projects"])],
        "bootstrap": {
            "lang": lang,
            "langUrls": urls,
            "static": settings.STATIC_URL,
            "api": {"lead": reverse("api_lead"), "chat": reverse("api_chat"), "stat": reverse("api_stat")},
            "media": data["media"],
            # tugash vaqti serverdan: soat foydalanuvchi kompyuteridagi noto'g'ri vaqtga bog'liq bo'lmaydi
            "promo": promo and {
                "end": int(promo.ends_at.timestamp() * 1000), "now": int(time.time() * 1000), "total": promo.days * 86400000,
                "hero": promo.show_hero, "side": promo.show_side,
            },
            **data["flags"],
        },
        "T": data["T"],
    }
    ctx["og_locale"] = OG_LOCALES.get(lang, "uz_UZ")
    ctx["jsonld"] = seo_jsonld(request, ctx["L"], data, ctx["abs_urls"], lang)
    return render(request, "core/index.html", ctx)


_client_ip = client_ip


def _rate_limited(request, scope, limit, seconds):
    """Umumiy keshda (barcha workerlar uchun bitta) hisoblagich: add + incr atomar."""
    key = f"rl:{scope}:{_client_ip(request)}"
    cache.add(key, 0, seconds)
    try:
        n = cache.incr(key)
    except ValueError:  # shu orada muddati tugagan bo'lsa
        cache.set(key, 1, seconds)
        n = 1
    return n > limit


def _foreign_origin(request):
    """Boshqa saytdan yuborilgan so'rov (brauzer Origin sarlavhasini o'zi qo'yadi)."""
    origin = request.META.get("HTTP_ORIGIN")
    if not origin:
        return False
    from urllib.parse import urlsplit

    host = (urlsplit(origin).hostname or "").lower()
    if settings.DEBUG:
        return False
    allowed = [h.lower().lstrip(".") for h in settings.ALLOWED_HOSTS]
    return not any(host == h or host.endswith("." + h) or h == "*" for h in allowed)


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
    if _foreign_origin(request):
        return JsonResponse({"ok": False, "error": "origin"}, status=403)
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
    analytics.link_lead(request, lead)
    notify_lead(lead)
    return JsonResponse({"ok": True})


@csrf_exempt  # sendBeacon sarlavha qo'sha olmaydi; himoya: Origin tekshiruvi va yangi yozuvlar chegarasi
@require_POST
def api_stat(request):
    """Tashrif ma'lumoti (static/js/stats.js). Har doim bo'sh javob: sayt ishiga ta'sir qilmaydi."""
    done = HttpResponse(status=204)
    if _foreign_origin(request) or int(request.META.get("CONTENT_LENGTH") or 0) > 8192:
        return done
    if analytics.is_bot(request.META.get("HTTP_USER_AGENT", "")) or request.user.is_staff:
        return done
    d = _payload(request)
    if isinstance(d, dict):
        # mobil operatorlarda ko'p odam bitta IP dan kiradi, shuning uchun chegara keng
        analytics.record(request, d, lambda: not _rate_limited(request, "stat", 200, 600))
    return done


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
    if _foreign_origin(request):
        return JsonResponse({"ok": False, "error": "origin"}, status=403)
    d = _payload(request)
    q = str(d.get("q", "")).strip()[:500]
    lang = d.get("lang") if d.get("lang") in texts.LANGS else _lang()
    if not q:
        return JsonResponse({"ok": False}, status=400)
    data = texts.build()
    key, go = detect_intent(q, data["site"].show_products)
    text, used_ai = "", False
    # AI limiti: bitta foydalanuvchi 10 daqiqada 15 ta, kuniga 60 ta savol; undan keyin tayyor javoblar
    if not _rate_limited(request, "ai10", 15, 600) and not _rate_limited(request, "aiday", 60, 86400):
        hist = d.get("h") if isinstance(d.get("h"), list) else []
        text = ai.ask(data, lang, q, [h for h in hist if isinstance(h, dict)]) or ""
        used_ai = bool(text)
    if not text:
        text = data["T"][lang]["bot"]["a"].get(key, "") or data["T"][lang]["bot"]["a"].get("def", "")
    if not _rate_limited(request, "chat", 60, 600):
        ChatLog.objects.create(question=q, intent=key, lang=lang, answer=text, ai=used_ai)
    return JsonResponse({"ok": True, "key": key, "go": go, "text": text, "ai": used_ai})


@require_GET
def robots_txt(request):
    # Admin manzili bu yerda yozilmaydi: robots.txt ni hamma o'qiydi (admin sahifalari o'zi noindex)
    lines = ["User-agent: *", "Disallow: /api/", f"Sitemap: {absolute(request, '/sitemap.xml')}"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


@require_GET
def favicon(request):
    return redirect(static("img/favicon.ico"))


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


def not_found(request, exception=None):
    """404 sahifa (faqat DEBUG=False da ko'rinadi). So'ralgan manzil sahifada takrorlanmaydi."""
    if request.path.startswith(("/api/", settings.MEDIA_URL, settings.STATIC_URL)):
        return HttpResponse("404", status=404, content_type="text/plain")
    lang = _lang()
    nf = dict(texts.base_texts()[lang]["nf"])
    try:
        for t in SiteText.objects.filter(key__startswith="nf."):
            nf[t.key[3:]] = getattr(t, f"value_{lang}") or nf.get(t.key[3:], "")
    except DatabaseError:  # baza ishlamasa ham sahifa ochiladi
        pass
    urls = lang_urls()
    return render(request, "core/404.html", {"lang": lang, "L": {"nf": nf}, "lang_urls": urls, "home": urls[lang]}, status=404)

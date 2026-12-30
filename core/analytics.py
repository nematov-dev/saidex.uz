"""Tashriflar analitikasi: tashrif qayerdan kelganini aniqlash va brauzer yuborgan ma'lumotni saqlash.

Ma'lumotni static/js/stats.js yuboradi. IP manzil saqlanmaydi, admin panelga kirganlar va botlar hisoblanmaydi.
"""
import re
from urllib.parse import parse_qs, urlsplit

from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import Visit

SECTIONS = [
    ("top", "Bosh ekran"), ("tariflar", "Tariflar"), ("tashrif", "3D ofisga tashrif"), ("mahsulotlar", "Tayyor mahsulotlar"),
    ("ishlab-chiqish", "Xizmatlar"), ("jarayon", "Ish jarayoni"), ("loyihalar", "Loyihalar"), ("fikrlar", "Mijozlar fikri"),
    ("aloqa", "Aloqa va ariza formasi"),
]
SECTION_IDS = {k for k, _ in SECTIONS}
ACTIONS = {
    "visit3d": "3D ofisga kirdi", "chat": "Chatni ochdi", "chat_msg": "Chatga savol yozdi", "form": "Formani to'ldira boshladi",
    "phone": "Telefon raqamini bosdi", "telegram": "Telegramni bosdi", "instagram": "Instagramni bosdi",
    "whatsapp": "WhatsAppni bosdi", "email": "Emailni bosdi",
}
SOURCES = {
    "instagram": "Instagram", "facebook": "Facebook", "meta": "Facebook yoki Instagram", "telegram": "Telegram", "google": "Google",
    "yandex": "Yandex", "bing": "Bing", "youtube": "YouTube", "tiktok": "TikTok", "linkedin": "LinkedIn", "whatsapp": "WhatsApp",
    "chatgpt": "ChatGPT", "direct": "To'g'ridan-to'g'ri",
}
ALIASES = {"ig": "instagram", "insta": "instagram", "fb": "facebook", "tg": "telegram", "yt": "youtube"}
HOSTS = [
    ("instagram", r"(^|\.)instagram\.com$"), ("facebook", r"(^|\.)(facebook\.com|fb\.com|fb\.me)$"),
    ("telegram", r"(^|\.)(t\.me|telegram\.(org|me)|org\.telegram\..*)$"), ("google", r"(^|\.)(google\.[a-z.]+|com\.google\..*)$"),
    ("yandex", r"(^|\.)(yandex\.[a-z.]+|ya\.ru)$"), ("bing", r"(^|\.)bing\.com$"), ("youtube", r"(^|\.)(youtube\.com|youtu\.be)$"),
    ("tiktok", r"(^|\.)tiktok\.com$"), ("linkedin", r"(^|\.)(linkedin\.com|lnkd\.in)$"), ("whatsapp", r"(^|\.)(whatsapp\.com|wa\.me)$"),
    ("chatgpt", r"(^|\.)(chatgpt\.com|openai\.com)$"),
]
AD = re.compile(r"paid|cpc|cpm|ppc|target|reklam|sponsor|^ads?$", re.I)
BIO = re.compile(r"^(bio|profil|profile|link_in_bio)$", re.I)
BOT = re.compile(
    r"bot\b|bot/|crawl|spider|slurp|headless|lighthouse|pagespeed|facebookexternalhit|facebookcatalog|meta-external|preview|monitor|"
    r"curl|wget|python|java/|go-http|okhttp|axios|node-fetch|scan|postman", re.I)
KEY = re.compile(r"^[a-z0-9-]{16,36}$")


def is_bot(ua):
    return not ua or bool(BOT.search(ua))


def detect_source(query, referrer, ua, own_host=""):
    """(manba, turi, kampaniya, reklama): turi "ad" = reklama, "bio" = profildagi havola, "" = belgilanmagan."""
    q = {k: v[0].strip() for k, v in parse_qs((query or "").lstrip("?")[:1500]).items() if v}
    medium = q.get("utm_medium", "")
    kind = "ad" if AD.search(medium) or q.get("gclid") else "bio" if BIO.search(medium) or q.get("utm_content") == "link_in_bio" else ""
    camp, content = q.get("utm_campaign", "")[:100], q.get("utm_content", "")[:100]
    src = re.sub(r"[^\w.-]+", "-", q.get("utm_source", "").lower())[:40].strip("-")
    src = ALIASES.get(src, src)
    if src:
        for name, rx in HOSTS:
            if re.search(rx, src):
                src = name
        return src, kind, camp, content
    try:
        host = (urlsplit(referrer or "").hostname or "").lower()
    except ValueError:
        host = ""
    if host.startswith("www."):
        host = host[4:]
    own = own_host.lower().split(":")[0]
    own = own[4:] if own.startswith("www.") else own
    if host and host != own:
        src = next((name for name, rx in HOSTS if re.search(rx, host)), host[:40])
    elif "Instagram" in ua or q.get("igsh") or q.get("igshid"):
        src = "instagram"
    elif re.search(r"FBAN|FBAV|FB_IAB", ua):
        src = "facebook"
    elif "Telegram" in ua:
        src = "telegram"
    elif q.get("gclid"):
        src = "google"
    elif q.get("fbclid"):
        src = "meta"
    else:
        src = "direct"
    return src, kind, camp, content


def source_label(source, kind=""):
    name = SOURCES.get(source, source)
    return name + {"ad": " reklama", "bio": " profil"}.get(kind, "")


def parse_ua(ua):
    """(qurilma, tizim, brauzer)"""
    os_ = next((n for n, rx in (("iOS", r"iPhone|iPad|iPod"), ("Android", r"Android"), ("Windows", r"Windows"), ("macOS", r"Mac OS X|Macintosh"), ("Linux", r"Linux")) if re.search(rx, ua)), "")
    device = "tablet" if re.search(r"iPad|Tablet", ua) or ("Android" in ua and "Mobile" not in ua) else "mobile" if re.search(r"Mobi|iPhone|Android", ua) else "desktop"
    browser = next((n for n, rx in (
        ("Instagram ichida", r"Instagram"), ("Facebook ichida", r"FBAN|FBAV|FB_IAB"), ("Telegram ichida", r"Telegram"), ("Yandex", r"YaBrowser|YaApp"),
        ("Samsung", r"SamsungBrowser"), ("Opera", r"OPR/|Opera"), ("Edge", r"Edg"), ("Firefox", r"Firefox|FxiOS"), ("Chrome", r"Chrome|CriOS"), ("Safari", r"Safari")) if re.search(rx, ua)), "")
    return device, os_, browser


def _int(v, top):
    try:
        return max(0, min(int(v), top))
    except (TypeError, ValueError, OverflowError):
        return 0


def _merge(old, new, allowed, top):
    """Brauzer jami qiymatni yuboradi: kattasi olinadi, shuning uchun takror yoki kechikkan so'rov zarar qilmaydi."""
    out = dict(old or {})
    for k, v in (new.items() if isinstance(new, dict) else ()):
        n = _int(v, top)
        if n and allowed(k) and (k in out or len(out) < 40):
            out[k] = max(n, _int(out.get(k), top))
    return out


def _action_ok(k):
    return k in ACTIONS or (k.startswith(("plan:", "project:")) and len(k) <= 120)


def record(request, d, may_create):
    """Tashrifni yaratadi yoki yangilaydi. may_create: yangi yozuvga ruxsat bormi (limit), funksiya."""
    key, visitor = str(d.get("k", "")), str(d.get("v", ""))
    if not KEY.match(key):
        return False
    ua = request.META.get("HTTP_USER_AGENT", "")[:400]
    if not Visit.objects.filter(key=key).exists():
        if not may_create():
            return False
        ref = str(d.get("r", ""))[:500]
        source, kind, camp, content = detect_source(str(d.get("q", "")), ref, ua, request.get_host())
        device, os_, browser = parse_ua(ua)
        country = request.META.get("HTTP_CF_IPCOUNTRY", "").upper()
        try:
            with transaction.atomic():
                Visit.objects.create(
                    key=key, visitor=visitor if KEY.match(visitor) else key, source=source, kind=kind, campaign=camp, ad=content,
                    referrer=ref.split("?")[0][:200], device=device, os=os_, browser=browser,
                    country=country if re.match(r"^[A-Z]{2}$", country) and country != "XX" else "",
                    city=_city(request),
                )
        except IntegrityError:  # ikkita so'rov bir vaqtda kelgan
            pass
    with transaction.atomic():
        v = Visit.objects.select_for_update().filter(key=key).first()
        if not v:
            return False
        v.seconds = max(v.seconds, _int(d.get("t"), 4 * 3600))
        v.scroll = max(v.scroll, _int(d.get("d"), 100))
        v.sections = _merge(v.sections, d.get("s"), SECTION_IDS.__contains__, 4 * 3600)
        v.actions = _merge(v.actions, d.get("a"), _action_ok, 1000)
        if d.get("l") in ("uz", "ru", "en"):
            v.lang = d["l"]
        v.last_seen = timezone.now()
        v.save(update_fields=["seconds", "scroll", "sections", "actions", "lang", "last_seen"])
    return True


def _city(request):
    """Shahar: faqat Cloudflare'da "Add visitor location headers" yoqilgan bo'lsa keladi."""
    raw = request.META.get("HTTP_CF_IPCITY", "")
    try:
        raw = raw.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return raw[:80]


def link_lead(request, lead):
    """Ariza qaysi tashrifdan kelganini bog'laydi (cookie'ni stats.js qo'yadi)."""
    key = request.COOKIES.get("sx_v", "")
    if KEY.match(key):
        Visit.objects.filter(key=key).update(lead=lead)

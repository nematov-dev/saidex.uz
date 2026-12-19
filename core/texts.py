"""Sayt matnlari: content/texts.json (asos) + admin paneldagi o'zgartirishlar.

Natija brauzerga window.T sifatida beriladi; sayt JS kodi shu obyekt bilan ishlaydi.
"""
import copy
import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings

from .models import ContactLink, ProcessStep, Product, Project, Service, SiteSettings, SiteText, Testimonial
from .text_catalog import set_path

LANGS = [code for code, _ in settings.LANGUAGES]


@lru_cache(maxsize=1)
def base_texts():
    path = Path(__file__).parent / "content" / "texts.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _tr(obj, field, lang):
    return getattr(obj, f"{field}_{lang}", None) or getattr(obj, f"{field}_uz", None) or ""


def build():
    """{"T": {uz, ru, en}, "media": {...}, "flags": {...}, "contacts": [...], "site": SiteSettings}.

    Har so'rovda bir nechta kichik so'rov: admin panelda o'zgartirilgan narsa darhol saytda ko'rinadi.
    """
    T = copy.deepcopy(base_texts())
    site = SiteSettings.load()
    texts = list(SiteText.objects.all())
    services = list(Service.objects.filter(is_active=True))
    steps = list(ProcessStep.objects.filter(is_active=True))
    projects = list(Project.objects.filter(is_active=True))
    reviews = list(Testimonial.objects.filter(is_active=True))
    products = list(Product.objects.filter(is_active=True))
    contacts = list(ContactLink.objects.filter(is_active=True))

    for lang in LANGS:
        L = T[lang]
        for t in texts:
            v = getattr(t, f"value_{lang}", "") or ""
            if not v.strip():
                continue
            set_path(L, t.key, [x.strip() for x in v.splitlines() if x.strip()] if t.is_list else v)
        if services:
            L["dev"]["items"] = [[_tr(s, "title", lang), _tr(s, "description", lang)] for s in services]
        if steps:
            L["proc"]["steps"] = [[_tr(s, "title", lang), _tr(s, "text", lang), _tr(s, "badge", lang)] for s in steps]
        if projects:
            L["work"]["items"] = [[_tr(p, "category", lang), _tr(p, "title", lang), _tr(p, "description", lang), _tr(p, "details", lang)] for p in projects]
        L["rev"]["items"] = [[_tr(r, "quote", lang), r.author, _tr(r, "role", lang)] for r in reviews]
        if products:
            L["prod"]["items"] = [
                [_tr(p, "name", lang), _tr(p, "description", lang), [f.strip() for f in _tr(p, "features", lang).splitlines() if f.strip()]]
                for p in products
            ]
            L["foot"]["s"] = [_tr(p, "name", lang) for p in products]
        L["contact"]["hoursV"] = _tr(site, "work_hours", lang)
        if site.address:
            L["contact"]["addrV"] = _tr(site, "address", lang)

    return {
        "T": T,
        "site": site,
        "contacts": contacts,
        "media": {
            "projects": [{"img": p.image.url if p.image else "", "ill": p.illustration, "url": p.url, "gh": p.github, "tech": [t.strip() for t in p.tech.split(",") if t.strip()]} for p in projects],
            "reviews": [{"img": r.avatar.url if r.avatar else ""} for r in reviews],
            "services": [{"kind": s.kind} for s in services],
        },
        "flags": {
            "showProducts": site.show_products,
            "hasProjects": bool(projects),
            "hasReviews": bool(reviews),
            "hasContacts": bool(contacts),
        },
    }


def lookup(lang_texts, key):
    cur = lang_texts
    for part in key.split("."):
        if not isinstance(cur, dict):
            return ""
        cur = cur.get(part)
    return cur if isinstance(cur, str) else ""

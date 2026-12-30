"""Admin > Analitika sahifasi uchun hisob-kitob."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from urllib.parse import urlencode

from django.utils import timezone

from .analytics import ACTIONS, SECTIONS, source_label
from .models import Visit

PERIODS = [("bugun", "Bugun"), ("kecha", "Kecha"), ("7", "7 kun"), ("30", "30 kun"), ("90", "90 kun")]
COUNTRIES = {
    "UZ": "O'zbekiston", "RU": "Rossiya", "KZ": "Qozog'iston", "KG": "Qirg'iziston", "TJ": "Tojikiston", "TM": "Turkmaniston", "TR": "Turkiya",
    "US": "AQSH", "DE": "Germaniya", "KR": "Janubiy Koreya", "AE": "BAA", "GB": "Buyuk Britaniya", "PL": "Polsha", "NL": "Niderlandiya",
    "FR": "Fransiya", "UA": "Ukraina", "CN": "Xitoy", "IN": "Hindiston", "SA": "Saudiya Arabistoni", "FI": "Finlandiya",
}
DEVICES = {"mobile": "Telefon", "desktop": "Kompyuter", "tablet": "Planshet"}
LANGS = {"uz": "O'zbekcha", "ru": "Ruscha", "en": "Inglizcha"}
AD_LINK = "https://saidex.uz/?utm_source=instagram&utm_medium=target&utm_campaign=reklama1"
BIO_LINK = "https://saidex.uz/?utm_source=instagram&utm_medium=profil"


def duration(sec):
    sec = int(sec or 0)
    return f"{sec} soniya" if sec < 60 else f"{sec // 60} daq {sec % 60} son" if sec < 3600 else f"{sec // 3600} soat {sec % 3600 // 60} daq"


def place(country, city=""):
    name = COUNTRIES.get(country, country) or "Noma'lum"
    return f"{city}, {name}" if city else name


def action_label(key):
    for prefix, text in (("plan:", "Tarif tanladi: "), ("project:", "Loyihani ochdi: ")):
        if key.startswith(prefix):
            return text + key[len(prefix):]
    return ACTIONS.get(key, key)


def path_text(sections):
    """Ko'rgan bo'limlari, eng uzoq turganidan boshlab."""
    names = dict(SECTIONS)
    return ", ".join(f"{names[k]} ({duration(s)})" for k, s in sorted((sections or {}).items(), key=lambda x: -x[1]) if k in names)


def _rows(counter, total, label=lambda k: k, limit=8):
    top = max(counter.values(), default=0) or 1
    return [{"label": label(k), "n": n, "pct": round(n * 100 / total) if total else 0, "w": round(n * 100 / top)} for k, n in counter.most_common(limit)]


def build(params):
    period = params.get("davr") if params.get("davr") in dict(PERIODS) else "7"
    now = timezone.localtime()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    start, end = {
        "bugun": (today, today + timedelta(days=1)), "kecha": (today - timedelta(days=1), today),
    }.get(period) or (today - timedelta(days=int(period) - 1), today + timedelta(days=1))
    qs = Visit.objects.filter(created_at__gte=start, created_at__lt=end)
    everything = list(qs.values("visitor", "created_at", "source", "kind", "campaign", "ad", "device", "country", "city", "lang",
                                "seconds", "sections", "actions", "lead_id"))

    # manba bo'yicha filtr: jadvaldagi qatorni bosganda
    src, sep, kind = str(params.get("manba", "")).partition("|")
    chosen = bool(src and sep)
    rows = [v for v in everything if v["source"] == src and v["kind"] == kind] if chosen else everything
    if chosen:
        qs = qs.filter(source=src, kind=kind)

    def link(**kw):
        p = {"davr": period, **({"manba": f"{src}|{kind}"} if chosen else {})}
        p.update(kw)
        return "?" + urlencode({k: v for k, v in p.items() if v})

    people = len({v["visitor"] for v in rows})
    leads = len({v["lead_id"] for v in rows if v["lead_id"]})
    avg = sum(v["seconds"] for v in rows) / len(rows) if rows else 0
    quick = sum(1 for v in rows if v["seconds"] < 10)
    ig = len({v["visitor"] for v in rows if v["source"] == "instagram"})
    ig_ad = len({v["visitor"] for v in rows if v["source"] == "instagram" and v["kind"] == "ad"})

    # grafik: bir kunlik davrda soatlar, aks holda kunlar
    hourly = period in ("bugun", "kecha")
    buckets = defaultdict(set)
    for v in rows:
        t = timezone.localtime(v["created_at"])
        buckets[t.hour if hourly else t.date()].add(v["visitor"])
    if hourly:
        slots = [(h, f"{h:02d}:00") for h in range(24)]
    else:
        slots = [((start + timedelta(days=i)).date(), (start + timedelta(days=i)).strftime("%d.%m")) for i in range((end - start).days)]
    peak = max((len(s) for s in buckets.values()), default=0)
    step = 4 if hourly else 1 if len(slots) <= 7 else 5 if len(slots) <= 30 else 15
    chart = [{"label": label, "n": len(buckets[k]), "h": round(len(buckets[k]) * 100 / peak, 1) if peak else 0, "tick": i % step == 0,
              "show": len(slots) <= 7 or (peak and len(buckets[k]) == peak)} for i, (k, label) in enumerate(slots)]

    # manbalar (filtrdan qat'i nazar hammasi ko'rinadi)
    groups = defaultdict(list)
    for v in everything:
        groups[(v["source"], v["kind"])].append(v)
    sources = []
    for (s, k), vs in groups.items():
        sources.append({
            "label": source_label(s, k), "people": len({v["visitor"] for v in vs}), "visits": len(vs),
            "avg": duration(sum(v["seconds"] for v in vs) / len(vs)), "leads": len({v["lead_id"] for v in vs if v["lead_id"]}),
            "on": chosen and (s, k) == (src, kind), "url": link(manba=f"{s}|{k}"),
        })
    sources.sort(key=lambda x: (-x["people"], x["label"]))
    top = max((s["people"] for s in sources), default=1)
    for s in sources:
        s["w"] = round(s["people"] * 100 / top)

    camps = defaultdict(list)
    for v in rows:
        if v["campaign"] or v["ad"]:
            camps[(source_label(v["source"], v["kind"]), v["campaign"] or "-", v["ad"])].append(v)
    campaigns = [{"source": s, "name": c, "ad": a, "people": len({v["visitor"] for v in vs}), "leads": len({v["lead_id"] for v in vs if v["lead_id"]})}
                 for (s, c, a), vs in camps.items()]
    campaigns.sort(key=lambda x: -x["people"])

    seen, spent = Counter(), Counter()
    acts, who_act = Counter(), defaultdict(set)
    for v in rows:
        for k, s in (v["sections"] or {}).items():
            seen[k] += 1
            spent[k] += s
        for k in (v["actions"] or {}):
            who_act[k].add(v["visitor"])
    for k, w in who_act.items():
        acts[k] = len(w)
    sections = [{"label": label, "n": seen[k], "pct": round(seen[k] * 100 / len(rows)), "avg": duration(spent[k] / seen[k])} for k, label in SECTIONS if seen[k]]

    def uniq(field):
        c = defaultdict(set)
        for v in rows:
            c[field(v)].add(v["visitor"])
        return Counter({k: len(s) for k, s in c.items()})

    recent = []
    for v in qs.select_related("lead").order_by("-created_at")[:15]:
        recent.append({"v": v, "who": v.who, "source": source_label(v.source, v.kind), "place": place(v.country, v.city),
                       "device": DEVICES.get(v.device, ""), "time": duration(v.seconds),
                       "path": path_text(v.sections), "acts": ", ".join(action_label(k) for k in (v.actions or {}))})
    return {
        "periods": [{"label": label, "url": link(davr=k), "on": k == period} for k, label in PERIODS],
        "chosen": source_label(src, kind) if chosen else "", "clear_url": link(manba=""),
        "online": Visit.objects.filter(last_seen__gte=now - timedelta(seconds=60)).count(),
        "stats": [
            {"title": "Kirgan odamlar", "value": people, "hint": f"{len(rows)} ta tashrif"},
            {"title": "Instagramdan", "value": ig, "hint": f"shundan reklamadan: {ig_ad}"},
            {"title": "O'rtacha vaqt", "value": duration(avg) if rows else "-", "hint": "saytda faol turgan vaqti"},
            {"title": "Darrov chiqib ketgan", "value": f"{round(quick * 100 / len(rows))}%" if rows else "-", "hint": "10 soniyadan kam turganlar"},
            {"title": "Ariza qoldirgan", "value": leads, "hint": f"kirganlarning {leads * 100 / people:.1f}%" if people else "hali yo'q"},
        ],
        "chart": chart, "peak": peak, "chart_title": "Odamlar, soatlar bo'yicha" if hourly else "Odamlar, kunlar bo'yicha",
        "sources": sources, "campaigns": campaigns[:10], "sections": sections,
        "actions": _rows(acts, people, action_label, 12),
        "places": _rows(uniq(lambda v: (v["country"], v["city"])), people, lambda k: place(*k)),
        "devices": _rows(uniq(lambda v: v["device"]), people, lambda k: DEVICES.get(k, "Noma'lum")),
        "langs": _rows(uniq(lambda v: v["lang"]), people, lambda k: LANGS.get(k, "Noma'lum")),
        "recent": recent, "ad_link": AD_LINK, "bio_link": BIO_LINK,
        "since": Visit.objects.order_by("created_at").values_list("created_at", flat=True).first(),
    }

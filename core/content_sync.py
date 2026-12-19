"""texts.json dan bazani to'ldiradi. Har `migrate` dan keyin avtomatik ishlaydi.

Faqat YO'Q yozuvlar qo'shiladi: admin panelda o'zgartirilgan narsa hech qachon ustidan yozilmaydi.
"""
from .text_catalog import SECTIONS, label_for, leaves


def _val(v):
    return "\n".join(v) if isinstance(v, list) else v


def sync(verbose=False):
    from .models import ContactLink, ProcessStep, Product, Service, SiteSettings, SiteText
    from .texts import LANGS, base_texts

    T = base_texts()
    SiteSettings.load()
    added = 0
    existing = set(SiteText.objects.values_list("key", flat=True))
    by_lang = {l: dict(leaves(T[l])) for l in LANGS}
    for pos, (key, v) in enumerate(leaves(T["uz"])):
        if key in existing:
            SiteText.objects.filter(key=key).update(position=pos)
            continue
        kw = {f"value_{l}": _val(by_lang[l].get(key, "")) for l in LANGS}
        SiteText.objects.create(key=key, section=SECTIONS.get(key.split(".")[0], key.split(".")[0]), label=label_for(key),
                                is_list=isinstance(v, list), position=pos, **kw)
        added += 1

    def seed(model, path, make):
        if model.objects.exists():
            return
        items = {l: _get(T[l], path) for l in LANGS}
        for i, _ in enumerate(items["uz"]):
            kw = {}
            for l in LANGS:
                row = items[l][i] if i < len(items[l]) else items["uz"][i]
                kw.update(make(row, l))
            model.objects.create(order=i, **_extra(model, i), **kw)

    seed(Service, "dev.items", lambda r, l: {f"title_{l}": r[0], f"description_{l}": r[1]})
    seed(ProcessStep, "proc.steps", lambda r, l: {f"title_{l}": r[0], f"text_{l}": r[1], f"badge_{l}": r[2]})
    # Loyihalar va mijozlar fikri namuna bilan to'ldirilmaydi: faqat admin paneldan qo'shiladi
    seed(Product, "prod.items", lambda r, l: {f"name_{l}": r[0], f"description_{l}": r[1], f"features_{l}": "\n".join(r[2])})
    if not ContactLink.objects.exists():
        for i, (pf, value) in enumerate([("telegram", "@saidex_uz"), ("phone", "+998 90 555 00 00"), ("instagram", "@saidex.uz"), ("website", "saidex.uz")]):
            ContactLink.objects.create(platform=pf, value=value, order=i, show_in_footer=pf in ("telegram", "instagram"))
    if verbose:
        print(f"Yangi matnlar: {added}")


def _get(d, path):
    for p in path.split("."):
        d = d[p]
    return d


def _extra(model, i):
    name = model.__name__
    if name == "Service":
        return {"kind": i % 4 + 1}
    if name == "Project":
        return {"illustration": i % 6 + 1}
    return {}

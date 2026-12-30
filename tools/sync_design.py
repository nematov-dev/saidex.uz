"""Dizayn papkasidan (index.html, i18n.js, visit.js, img/, lib/) Django fayllarini yangilaydi.

Ishlatish:  python tools/sync_design.py <dizayn papkasi>
Yaratadi: templates/core/index.html, templates/core/_products.html, static/css/site.css,
          static/js/site.js, static/js/visit.js, core/content/texts.json, static/img, static/lib.
Har bir almashtirish aniq bir marta topilishi shart, aks holda skript to'xtaydi (dizayn kodi o'zgargan bo'lsa).
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

D = Path(sys.argv[1])
P = Path(__file__).resolve().parent.parent


def R(s, a, b, count=1):
    n = s.count(a)
    if n != count:
        sys.exit(f"Topilmadi ({n} marta): {a[:100]!r}")
    return s.replace(a, b)


# Telefon sozlamasida shrift kattalashtirilgan bo'lsa (Instagram, Telegram ichki brauzeri) matn qutisidan chiqib ketmasin:
# --tz = o'sha kattalashtirish (index.html dagi kichik skript o'lchaydi). Sarlavha va namuna oynalar dizayn o'lchamida qoladi,
# o'qiladigan matn ko'pi bilan 15% kattalashadi (--tr).
SIZE = r"(?:clamp\((?:[^()]|\([^()]*\))*\)|[\d.]+px)"
MOCK = re.compile(r"\.(?:tabs3|br|pho|m|kb|ed|edh|pv2|pvn|pvh|pvg|tg|tgh|tgb|ig|log|aiq|res|lang|cb-hi)\b|#dcode")


def fit_fonts(css):
    def rule(m):
        def size(d):
            big = MOCK.search(m[1]) or float(re.search(r"[\d.]+", d[2])[0]) >= 20
            return f"{d[1]}calc({d[2]}/var(--{'tz' if big else 'tr'},1))"
        return m[1] + "{" + re.sub(rf"(font(?:-size)?:\s*(?:\d+ )?)({SIZE})", size, m[2]) + "}"
    return re.sub(r"([^{}]+)\{([^{}]*)\}", rule, css)


# ---------- texts.json ----------
raw = subprocess.run(["node", "-e", f"global.window={{}};require({json.dumps(str(D / 'i18n.js'))});process.stdout.write(JSON.stringify(window.T))"],
                     capture_output=True, text=True, check=True, encoding="utf-8").stdout
T = json.loads(raw)
EXTRA = {
    "uz": {"hero.b1dev": "Xizmatlarni ko'rish", "foot.hsDev": "Xizmatlar",
           "visit.listNp": ["Eshik oldida kutib olish", "Qabulxonada suhbat", "Qilingan loyihalar", "Dasturchilar bo'limi", "Uchrashuv xonasi"],
           "visit.d3np": "Biznesingiz uchun dasturni buyurtma asosida ishlab chiqamiz. Nimadan boshlaymiz?",
           "contact.ok": "Rahmat! Arizangiz qabul qilindi. Tez orada siz bilan bog'lanamiz.",
           "contact.err": "Yuborib bo'lmadi. Iltimos, qayta urinib ko'ring yoki Telegram orqali yozing.",
           "contact.sending": "Yuborilmoqda…", "bot.qDev": "Ishlab chiqish",
           "work.more": 'Batafsil', "work.gh": "GitHub'da ko'rish", "work.site": 'Ochish', "work.tech": 'Texnologiyalar', "work.close": 'Yopish', "contact.addrL": 'Manzil', "contact.addrV": "O'zbekiston, Toshkent", "contact.hours": 'Ish vaqti', "contact.pl": {'telegram': 'Telegram', 'instagram': 'Instagram', 'phone': 'Telefon', 'whatsapp': 'WhatsApp', 'email': 'Email', 'website': 'Sayt', 'facebook': 'Facebook', 'youtube': 'YouTube', 'linkedin': 'LinkedIn', 'tiktok': 'TikTok'},
           "meta.title": "Saidex: IT xizmatlar, veb-sayt va Telegram bot yaratish, AI agentlar | Toshkent",
           "meta.desc": "Saidex IT kompaniyasi: veb-sayt yasash, Telegram bot yaratish, AI agent va AI operatorlar, CRM va biznesni avtomatlashtirish, tayyor IT mahsulotlar. Toshkent, butun O'zbekiston bo'ylab. Bepul konsultatsiya.",
           "meta.kw": "Saidex, saidex.uz, IT xizmatlar, IT kompaniya, IT kompaniya Toshkent, IT mahsulotlar, veb-sayt yasash, sayt yaratish, sayt buyurtma qilish, internet do'kon yaratish, Telegram bot yasash, bot yaratish, Telegram bot buyurtma, AI agent, AI agent yaratish, sun'iy intellekt, AI operator, chatbot, CRM tizimi, biznesni avtomatlashtirish, mobil ilova yaratish, dasturlash xizmatlari, dasturchi Toshkent, O'zbekiston"},
    "ru": {"hero.b1dev": "Смотреть услуги", "foot.hsDev": "Услуги",
           "visit.listNp": ["Встреча у двери", "Разговор на ресепшене", "Наши проекты", "Отдел разработки", "Переговорная"],
           "visit.d3np": "Разработаем программу под ваш бизнес на заказ. С чего начнём?",
           "contact.ok": "Спасибо! Заявка принята. Мы скоро свяжемся с вами.",
           "contact.err": "Не удалось отправить. Попробуйте ещё раз или напишите в Telegram.",
           "contact.sending": "Отправка…", "bot.qDev": "Разработка",
           "work.more": 'Подробнее', "work.gh": 'Смотреть на GitHub', "work.site": 'Открыть', "work.tech": 'Технологии', "work.close": 'Закрыть', "contact.addrL": 'Адрес', "contact.addrV": 'Узбекистан, Ташкент', "contact.hours": 'Время работы', "contact.pl": {'telegram': 'Telegram', 'instagram': 'Instagram', 'phone': 'Телефон', 'whatsapp': 'WhatsApp', 'email': 'Почта', 'website': 'Сайт', 'facebook': 'Facebook', 'youtube': 'YouTube', 'linkedin': 'LinkedIn', 'tiktok': 'TikTok'},
           "meta.title": "Saidex: IT-услуги, создание сайтов и Telegram-ботов, AI-агенты | Ташкент",
           "meta.desc": "IT-компания Saidex: создание сайтов, разработка Telegram-ботов, AI-агенты и AI-операторы, CRM и автоматизация бизнеса, готовые IT-продукты. Ташкент, по всему Узбекистану. Бесплатная консультация.",
           "meta.kw": "Saidex, saidex.uz, IT-услуги, IT-компания, IT-компания Ташкент, IT-продукты, создание сайтов, разработка сайтов, заказать сайт, интернет-магазин под ключ, создание Telegram-бота, разработка ботов, заказать бота, AI-агент, разработка AI-агентов, искусственный интеллект, AI-оператор, чат-бот, CRM-система, автоматизация бизнеса, разработка мобильных приложений, разработка ПО, Ташкент, Узбекистан"},
    "en": {"hero.b1dev": "See services", "foot.hsDev": "Services",
           "visit.listNp": ["Welcome at the door", "Talk at reception", "Our projects", "Development team", "Meeting room"],
           "visit.d3np": "We build custom software for your business. Where shall we start?",
           "contact.ok": "Thank you! Your request has been received. We will contact you soon.",
           "contact.err": "Could not send. Please try again or message us on Telegram.",
           "contact.sending": "Sending…", "bot.qDev": "Development",
           "work.more": 'Details', "work.gh": 'View on GitHub', "work.site": 'Open', "work.tech": 'Tech stack', "work.close": 'Close', "contact.addrL": 'Address', "contact.addrV": 'Uzbekistan, Tashkent', "contact.hours": 'Working hours', "contact.pl": {'telegram': 'Telegram', 'instagram': 'Instagram', 'phone': 'Phone', 'whatsapp': 'WhatsApp', 'email': 'Email', 'website': 'Website', 'facebook': 'Facebook', 'youtube': 'YouTube', 'linkedin': 'LinkedIn', 'tiktok': 'TikTok'},
           "meta.title": "Saidex: IT services, website and Telegram bot development, AI agents | Tashkent",
           "meta.desc": "Saidex is an IT company in Uzbekistan: website development, Telegram bot development, AI agents and AI operators, CRM and business automation, ready-made IT products. Based in Tashkent. Free consultation.",
           "meta.kw": "Saidex, saidex.uz, IT services, IT company, IT company Tashkent, IT products, website development, web design, build a website, e-commerce website, Telegram bot development, chatbot development, AI agent, AI agent development, artificial intelligence, AI operator, chatbot, CRM system, business automation, mobile app development, software development, Uzbekistan"},
}
for l, d in EXTRA.items():
    for k, v in d.items():
        a, b = k.split(".")
        T[l].setdefault(a, {})[b] = v
    T[l]["contact"].setdefault("hoursV", "")
for l, d in json.loads((P / "core/content/plans.json").read_text(encoding="utf-8")).items():
    T[l]["plans"] = d  # tariflar bo'limi faqat Django versiyada bor
(P / "core/content/texts.json").write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding="utf-8")

# ---------- assets ----------
for sub in ("img", "lib"):
    shutil.copytree(D / sub, P / "static" / sub, dirs_exist_ok=True)
for f in ("manager-back.png", "manager.png", "recep.png"):  # ishlatilmaydi
    (P / "static/img/office" / f).unlink(missing_ok=True)

EXTRA_CSS = """
/* reviews: auto-scrolling marquee (Django) */
.rmq{display:block;overflow:hidden;margin:0;padding:6px 0;-webkit-mask-image:linear-gradient(90deg,transparent,#000 7%,#000 93%,transparent);mask-image:linear-gradient(90deg,transparent,#000 7%,#000 93%,transparent)}
.rtrack{display:flex;gap:16px;width:max-content;will-change:transform}
.rmq{cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none}
.rmq.drag{cursor:grabbing}
.rmq img{-webkit-user-drag:none}
.rtrack .q{width:min(390px,82vw);flex:none;transition:transform .35s ease,border-color .35s ease}
.rtrack .q:hover{transform:translateY(-4px);border-color:rgba(141,180,255,.6)}

/* chatbot AI javoblari: qatorlar saqlansin */
.cb-m.b{white-space:pre-line}
/* portfolio: marquee + detail dialog (Django) */
.wmq .wk{width:min(380px,82vw);flex:none;cursor:pointer;transition:transform .35s ease,border-color .35s ease,box-shadow .35s ease}
.wmq .wk:hover,.wmq .wk:focus-visible{transform:translateY(-4px);border-color:rgba(141,180,255,.55);box-shadow:0 18px 40px rgba(6,14,40,.35);outline:none}
.wmq .wk .tx p{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.wk-more{font-size:14px;font-weight:600;color:var(--sky);margin-top:4px}
.wkm{position:fixed;inset:0;z-index:300;display:grid;place-items:center;padding:20px}
.wkm[hidden]{display:none}
.wkm-bg{position:absolute;inset:0;background:rgba(6,14,40,.72);backdrop-filter:blur(6px);animation:wkmF .25s ease}
.wkm-box{position:relative;width:min(920px,100%);max-height:calc(100vh - 40px);overflow:auto;background:var(--s2);border:1px solid var(--line);border-radius:22px;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);animation:wkmU .3s cubic-bezier(.2,.8,.2,1)}
.wkm-img{background:#0f1f4d;min-height:100%;display:flex;align-items:center}
.wkm-img img,.wkm-img svg{width:100%;height:100%;object-fit:cover;display:block;aspect-ratio:16/10}
.wkm-tx{padding:30px 30px 28px;display:flex;flex-direction:column;gap:12px}
.wkm-tx h3{font-size:24px;line-height:1.25}
.wkm-d{color:var(--mute);font-size:15.5px;line-height:1.6}
.wkm-d ul{margin:0;padding-left:18px;display:grid;gap:6px}
.wkm-tx h4{font-size:14px;color:var(--sky);margin:6px 0 -4px}
.wkm-tags{display:flex;flex-wrap:wrap;gap:8px}
.wkm-tags span{font-size:13px;font-weight:600;padding:6px 11px;border-radius:999px;background:rgba(61,107,255,.16);border:1px solid rgba(141,180,255,.3)}
.wkm-btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:auto;padding-top:10px}
.wkm-btns a{display:inline-flex;align-items:center;gap:9px;padding:12px 18px;border-radius:12px;font-weight:600;text-decoration:none;transition:transform .2s ease,background .2s ease}
.wkm-gh{background:#EAF0FF;color:#152c66}
.wkm-site{background:var(--blue);color:#fff}
.wkm-btns a:hover{transform:translateY(-2px)}
.wkm-x{position:absolute;top:12px;right:12px;width:40px;height:40px;border-radius:50%;border:0;background:rgba(6,14,40,.6);color:#fff;font-size:24px;line-height:1;cursor:pointer;z-index:2}
@keyframes wkmF{from{opacity:0}}
@keyframes wkmU{from{opacity:0;transform:translateY(18px) scale(.98)}}
@media(max-width:760px){.wkm-box{grid-template-columns:minmax(0,1fr)}.wkm-tx{padding:22px}}
@media(prefers-reduced-motion:reduce){.wkm-bg,.wkm-box{animation:none}}
"""

# ---------- index.html -> template + css + js ----------
s = (D / "index.html").read_text(encoding="utf-8")
m = re.search(r"<style>\n?(.*?)</style>", s, re.S)
(P / "static/css/site.css").write_text(fit_fonts(m.group(1) + EXTRA_CSS).replace(".lang button", ".lang [data-l]"), encoding="utf-8")
s = s.replace(m.group(0), "<link rel=\"stylesheet\" href=\"{% static 'css/site.css' %}\">")
m = re.search(r'<script src="i18n.js"></script>\n<script>\n(.*?)</script>\n', s, re.S)
js = m.group(1)
s = s.replace(m.group(0), "@@SCRIPTS@@\n")
s = R(s, '<script src="lib/three.min.js"></script>\n<script src="visit.js"></script>\n', "")
s = re.sub(r'<script type="module">.*?</script>\n?', "", s, flags=re.S)  # artifact runtime
s = re.sub(r'<meta name="claude:search"[^>]*>\n', "", s)
s = re.sub(r'(src|href)="img/([^"]+)"', lambda m: f"{m.group(1)}=\"{{% static 'img/{m.group(2)}' %}}\"", s)
s = re.sub(r'(<(\w+)\b[^<>]*\sdata-t="([\w.]+)"[^<>]*>)([^<]*)(</\2>)',
           lambda m: f'{m.group(1)}{{% t "{m.group(3)}"{" h2=1" if m.group(2) == "h2" else ""} %}}{m.group(5)}', s)
s = re.sub(r'(\sdata-tp="([\w.]+)")', lambda m: f'{m.group(1)} placeholder="{{% t "{m.group(2)}" %}}"', s)

s = R(s, '<html lang="uz">', '<html lang="{{ lang }}">')
s = re.sub(r"<title>[^<]*</title>", lambda _: """<title>{% t "meta.title" %}</title>
<meta name="description" content="{% t "meta.desc" %}">
<link rel="canonical" href="{{ abs_urls|get_item:lang }}">
{% for code, url in abs_urls.items %}<link rel="alternate" hreflang="{{ code }}" href="{{ url }}">
{% endfor %}<link rel="alternate" hreflang="x-default" href="{{ abs_urls.uz }}">
<meta property="og:type" content="website">
<meta property="og:title" content="{% t "meta.title" %}">
<meta property="og:description" content="{% t "meta.desc" %}">
<meta property="og:url" content="{{ abs_urls|get_item:lang }}">
<meta property="og:image" content="{{ site_url }}{% static 'img/og.png' %}">
<meta name="keywords" content="{% t "meta.kw" %}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:site_name" content="Saidex">
<meta property="og:locale" content="{{ og_locale }}">
<meta property="og:image:width" content="1500">
<meta property="og:image:height" content="500">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{% t "meta.title" %}">
<meta name="twitter:description" content="{% t "meta.desc" %}">
<meta name="twitter:image" content="{{ site_url }}{% static 'img/og.png' %}">
{% if site.google_verify %}<meta name="google-site-verification" content="{{ site.google_verify }}">
{% endif %}{% if site.yandex_verify %}<meta name="yandex-verification" content="{{ site.yandex_verify }}">
{% endif %}<script type="application/ld+json">{{ jsonld|safe }}</script>
<meta name="theme-color" content="#13285c">""", s, count=1)
s = R(s, "<link rel=\"icon\" href=\"{% static 'img/favicon.svg' %}\" type=\"image/svg+xml\">",
      "<link rel=\"icon\" href=\"{% static 'img/favicon.svg' %}\" type=\"image/svg+xml\">\n<link rel=\"icon\" href=\"{% static 'img/favicon.ico' %}\" sizes=\"any\">\n<link rel=\"apple-touch-icon\" href=\"{% static 'img/favicon-180.png' %}\">")
if '<li><a href="#mahsulotlar" data-t="nav.prod">' in s:  # tepadagi menyu havolalari (dizayndan olib tashlangan bo'lishi mumkin)
    s = R(s, '<li><a href="#mahsulotlar" data-t="nav.prod">{% t "nav.prod" %}</a></li>',
          '{% if flags.showProducts %}<li><a href="#mahsulotlar" data-t="nav.prod">{% t "nav.prod" %}</a></li>{% endif %}')
s = R(s, '<button type="button" data-l="uz" aria-pressed="true">UZ</button><button type="button" data-l="ru" aria-pressed="false">RU</button><button type="button" data-l="en" aria-pressed="false">EN</button>',
      '{% for code, url in lang_urls.items %}<a href="{{ url }}" hreflang="{{ code }}" role="button" data-l="{{ code }}" aria-pressed="{% if code == lang %}true{% else %}false{% endif %}">{{ code|upper }}</a>{% endfor %}')
s = R(s, '<a class="btn pri" href="#mahsulotlar"><span data-t="hero.b1">{% t "hero.b1" %}</span>',
      '{% if flags.showProducts %}<a class="btn pri" href="#mahsulotlar"><span data-t="hero.b1">{% t "hero.b1" %}</span>{% else %}<a class="btn pri" href="#ishlab-chiqish"><span data-t="hero.b1dev">{% t "hero.b1dev" %}</span>{% endif %}')
m = re.search(r'<section class="band alt" id="mahsulotlar">.*?</section>\n', s, re.S)
(P / "templates/core/_products.html").write_text(
    "{% load saidex %}{# \"Tayyor mahsulotlar\" bo'limi. Admin > Sayt sozlamalari > show_products bilan yoqiladi. #}\n" + m.group(0), encoding="utf-8")
s = s.replace(m.group(0), '{% if flags.showProducts %}{% include "core/_products.html" %}{% endif %}\n')
# Loyihalar va fikrlar faqat admin paneldan: yozuv bo'lmasa bo'lim umuman chiqmaydi, namuna/izoh yo'q
for key in ("work", "rev"):
    s = R(s, f'\n    <p class="note" data-t="{key}.note">{{% t "{key}.note" %}}</p>', "")
s = R(s, '<p class="note" data-t="contact.note">{% t "contact.note" %}</p>', '')
for sid, flag in (("loyihalar", "hasProjects"), ("fikrlar", "hasReviews")):
    m = re.search(rf'<section class="band[^"]*" id="{sid}">.*?</section>\n', s, re.S)
    s = s.replace(m.group(0), f"{{% if flags.{flag} %}}" + m.group(0).rstrip("\n") + "{% endif %}\n")
s = R(s, '<li><a href="#loyihalar" data-t="nav.work">{% t "nav.work" %}</a></li>', '{% if flags.hasProjects %}<li><a href="#loyihalar" data-t="nav.work">{% t "nav.work" %}</a></li>{% endif %}')
s = R(s, '<li><a href="#fikrlar" data-t="nav.rev">{% t "nav.rev" %}</a></li>', '{% if flags.hasReviews %}<li><a href="#fikrlar" data-t="nav.rev">{% t "nav.rev" %}</a></li>{% endif %}')
# Aloqa kanallari admin paneldan (Aloqa kanallari jadvali)
m = re.search(r'<div class="ways">.*?\n      </div>\n', s, re.S)
s = s.replace(m.group(0), """<div class="ways">
        {% for c in contacts %}<a class="way" href="{{ c.href }}"{% if c.external %} target="_blank" rel="noopener"{% endif %}><div class="ic">{% include "core/_icon.html" with p=c.platform %}</div><div>{% if c.label %}<span>{{ c.label }}</span>{% else %}<span data-t="contact.pl.{{ c.platform }}">{% t "contact.pl."|add:c.platform %}</span>{% endif %}<b>{{ c.value }}</b></div></a>
        {% endfor %}<div class="way"><div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="#8DB4FF" stroke-width="2" stroke-linejoin="round"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/></svg></div><div><span data-t="contact.addrL">{% t "contact.addrL" %}</span><b data-t="contact.addrV">{% t "contact.addrV" %}</b></div></div>
        {% if site.work_hours %}<div class="way"><div class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="#8DB4FF" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg></div><div><span data-t="contact.hours">{% t "contact.hours" %}</span><b data-t="contact.hoursV">{% t "contact.hoursV" %}</b></div></div>{% endif %}
      </div>
""")
s = R(s, '<li data-t="foot.city">{% t "foot.city" %}</li>', '')  # manzil futerda emas, aloqa bo'limida
s = R(s, '<li><a href="https://t.me/saidex_uz">Telegram</a></li>',
      '{% for c in footer_contacts %}<li><a href="{{ c.href }}"{% if c.external %} target="_blank" rel="noopener"{% endif %}>{% if c.label %}{{ c.label }}{% else %}<span data-t="contact.pl.{{ c.platform }}">{% t "contact.pl."|add:c.platform %}</span>{% endif %}</a></li>{% endfor %}')
s = R(s, '<h4 data-t="foot.hs">{% t "foot.hs" %}</h4>', '{% if flags.showProducts %}<h4 data-t="foot.hs">{% t "foot.hs" %}</h4>{% else %}<h4 data-t="foot.hsDev">{% t "foot.hsDev" %}</h4>{% endif %}')
s = R(s, '<form id="f">', '<form id="f" method="post" action="{% url \'api_lead\' %}">{% csrf_token %}\n      <input type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">')
s = R(s, "@@SCRIPTS@@", """{{ T|json_script:"saidex-texts" }}
{{ bootstrap|json_script:"saidex-data" }}
<script>window.T=JSON.parse(document.getElementById('saidex-texts').textContent);window.SAIDEX=JSON.parse(document.getElementById('saidex-data').textContent);</script>
<script src="{% static 'js/site.js' %}"></script>
<script src="{% static 'lib/three.min.js' %}"></script>
<script src="{% static 'js/visit.js' %}"></script>""")
# Tariflar va chegirma: templates/core/_plans.html, _promo_hero.html, static/css/plans.css, static/js/plans.js (qo'lda yoziladi)
s = R(s, "<link rel=\"stylesheet\" href=\"{% static 'css/site.css' %}\">", "<link rel=\"stylesheet\" href=\"{% static 'css/site.css' %}\">\n<link rel=\"stylesheet\" href=\"{% static 'css/plans.css' %}\">\n<link rel=\"stylesheet\" href=\"{% static 'css/mobile.css' %}\">\n<link rel=\"stylesheet\" href=\"{% static 'css/cards.css' %}\">")
# Tashriflar analitikasi: site.js dan oldin, chunki site.js til almashganda manzildagi utm belgilarini olib tashlaydi
s = R(s, "<script src=\"{% static 'js/site.js' %}\"></script>", "<script src=\"{% static 'js/stats.js' %}\"></script>\n<script src=\"{% static 'js/site.js' %}\"></script>")
s = R(s, "<body>\n", "<body>\n{% include \"core/_text_zoom.html\" %}\n")
s = R(s, "<script src=\"{% static 'js/site.js' %}\"></script>", "<script src=\"{% static 'js/site.js' %}\"></script>\n<script src=\"{% static 'js/plans.js' %}\"></script>")
s = R(s, '<section class="band alt" id="tashrif">', '{% if flags.hasPlans %}{% include "core/_plans.html" %}{% endif %}\n<section class="band{% if not flags.hasPlans %} alt{% endif %}" id="tashrif">')
s = R(s, '<section class="band dev" id="ishlab-chiqish">', '<section class="band{% if flags.hasPlans %} alt{% endif %} dev" id="ishlab-chiqish">')
s = R(s, '      <h1 class="in-a d1"', '      {% include "core/_promo_hero.html" %}\n      <h1 class="in-a d1"')
s = R(s, '<li><a href="#tashrif" data-t="nav.visit">', '{% if flags.hasPlans %}<li><a href="#tariflar" data-t="plans.eb">{% t "plans.eb" %}</a></li>{% endif %}<li><a href="#tashrif" data-t="nav.visit">')
# SEO: ro'yxatlar serverda ham chiqadi (Google JS ishlamasdan o'qiydi), keyin site.js o'rniga to'liq kartalarni qo'yadi
for a, b in (
    ('<div class="dlist" id="devs"></div>',
     '<div class="dlist" id="devs">{% for d in L.dev.items %}<div class="dl"><div><h3>{{ d.0 }}</h3><p>{{ d.1 }}</p></div></div>{% endfor %}</div>'),
    ('<div class="steps" id="steps"></div>',
     '<div class="steps" id="steps">{% for s in L.proc.steps %}<div class="step"><div class="n">{{ forloop.counter }}</div><h3>{{ s.0 }}</h3><p>{{ s.1 }}</p><small>{{ s.2 }}</small></div>{% endfor %}</div>'),
    ('<div class="wgrid" id="works"></div>',
     '<div class="wgrid" id="works">{% for w in works %}<article class="wk"><div class="shot">{% if w.img %}<img src="{{ w.img }}" alt="{{ w.title }}" loading="lazy" style="width:100%;height:100%;object-fit:cover">{% endif %}</div><div class="tx"><span class="tag">{{ w.cat }}</span><h3>{{ w.title }}</h3><p>{{ w.desc }}</p></div></article>{% endfor %}</div>'),
    ('<div class="rgrid" id="reviews"></div>',
     '<div class="rgrid" id="reviews">{% for r in L.rev.items %}<figure class="q"><blockquote>{{ r.0 }}</blockquote><figcaption class="who"><div><b>{{ r.1 }}</b><span>{{ r.2 }}</span></div></figcaption></figure>{% endfor %}</div>'),
    ('<ul id="fs"></ul>',
     '<ul id="fs">{% if not flags.showProducts %}{% for d in L.dev.items %}<li><a href="#ishlab-chiqish">{{ d.0 }}</a></li>{% endfor %}{% endif %}</ul>'),
):
    s = R(s, a, b)
left = [l for l in re.findall(r'data-t="[^"]+"[^>]*>(?!\{%)[^<]+<', s)]
(P / "templates/core/index.html").write_text("{% load static saidex %}" + s, encoding="utf-8")

# ---------- site.js ----------
j = js
# til tugmalari haqiqiy havola: Google /ru/ va /en/ ni topadi, odam uchun esa sahifa yangilanmasdan almashadi
j = R(j, "document.querySelectorAll('.lang button').forEach(b=>b.setAttribute(",
      "document.title=L.meta.title;document.querySelectorAll('.lang [data-l]').forEach(b=>b.setAttribute(")
j = R(j, "document.querySelectorAll('.lang button').forEach(b=>b.addEventListener('click',()=>apply(b.dataset.l)));",
      "document.querySelectorAll('.lang [data-l]').forEach(b=>b.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();apply(b.dataset.l)}));")
j = R(j, "const ic=[", "// Saidex sayti: window.T (matnlar) va window.SAIDEX (sozlamalar) shablondan keladi.\nconst S=window.SAIDEX||{},ST=S.static||'/static/',PROD=!!S.showProducts;\nconst svc=(S.media&&S.media.services)||[],kindOf=i=>((svc[i]&&svc[i].kind)||i%4+1)-1;\nconst esc=v=>String(v??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',\"'\":'&#39;'}[c]));\nconst ic=[")
j = R(j, "const $=id=>document.getElementById(id);", """const $=id=>document.getElementById(id);
const csrf=()=>(document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)||[])[1]||(document.querySelector('[name=csrfmiddlewaretoken]')||{}).value||'';
const post=(url,data)=>fetch(url,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRFToken':csrf()},body:JSON.stringify(data)});""")
j = R(j, "let lang='uz',slide=0;\ntry{const s=localStorage.getItem('saidex-lang');if(s&&T[s])lang=s}catch(e){}", "let lang=T[S.lang]?S.lang:'uz',slide=0;")
j = R(j, "try{localStorage.setItem('saidex-lang',l)}catch(e){}", "try{localStorage.setItem('saidex-lang',l)}catch(e){}\n if(S.langUrls&&S.langUrls[l]&&location.pathname!==S.langUrls[l])history.replaceState(null,'',S.langUrls[l]+location.hash);")
j = R(j, "['mahsulotlar','prod'],", "...(PROD?[['mahsulotlar','prod']]:[]),")
j = R(j, " $('prods').innerHTML=L.prod.items.map(", " if($('prods'))$('prods').innerHTML=L.prod.items.map(")
j = R(j, "['loyihalar','work'],['fikrlar','rev'],", "...(S.hasProjects?[['loyihalar','work']]:[]),...(S.hasReviews?[['fikrlar','rev']]:[]),")
j = R(j, " $('vlist').innerHTML=L.visit.list.map(", " $('vlist').innerHTML=(PROD?L.visit.list:L.visit.listNp).map(")
WORKS_JS = r""" if($('works')){const md=(S.media&&S.media.projects)||[],it=L.work.items||[];window.SXW={L,it,md};const cards=it.map((p,i)=>{const m=md[i]||{},pic=m.img?`<img src="${esc(m.img)}" alt="${esc(p[1])}" loading="lazy" style="width:100%;height:100%;object-fit:cover">`:shots[((m.ill||i+1)-1)%shots.length];return `<article class="wk" data-i="${i}" tabindex="0" role="button"><div class="shot">${pic}</div><div class="tx"><span class="tag">${esc(p[0])}</span><h3>${esc(p[1])}</h3><p>${esc(p[2])}</p><span class="wk-more">${esc(L.work.more||'')} <span aria-hidden="true">→</span></span></div></article>`});let set=[];if(cards.length){while(set.length<6)set=set.concat(cards)}const el=$('works');el.classList.add('rmq','wmq');el.innerHTML=`<div class="rtrack" style="--rdur:${set.length*8}s">${set.join('')}${set.join('').replace(/<article class="wk" data-i="(\d+)" tabindex="0"/g,'<article class="wk" data-i="$1" tabindex="-1" aria-hidden="true"')}</div>`;
 if(!window.__wkm){window.__wkm=1;const dlg=document.createElement('div');dlg.className='wkm';dlg.hidden=true;document.body.appendChild(dlg);const GH='<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.1.79-.25.79-.56v-2c-3.2.7-3.87-1.54-3.87-1.54-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.74.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.28 1.18-3.09-.12-.29-.51-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.18 1.83 1.18 3.09 0 4.42-2.69 5.39-5.26 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z"/></svg>';const close=()=>{dlg.hidden=true;document.documentElement.style.overflow='';if(dlg._from)dlg._from.focus()};const open=(i,from)=>{const W=window.SXW,p=W.it[i],m=W.md[i]||{},LL=W.L.work;if(!p)return;const pic=m.img?`<img src="${esc(m.img)}" alt="${esc(p[1])}">`:shots[((m.ill||i+1)-1)%shots.length],ls=String(p[3]||p[2]||'').split(/\n+/).map(x=>x.trim()).filter(Boolean),body=ls.length>1?`<ul>${ls.map(x=>`<li>${esc(x.replace(/^[-•*]\s*/,''))}</li>`).join('')}</ul>`:`<p>${esc(ls[0]||'')}</p>`,tech=(m.tech||[]).map(t=>`<span>${esc(t)}</span>`).join('');dlg.innerHTML=`<div class="wkm-bg" data-x></div><div class="wkm-box" role="dialog" aria-modal="true" aria-label="${esc(p[1])}"><button type="button" class="wkm-x" data-x aria-label="${esc(LL.close||'Close')}">×</button><div class="wkm-img">${pic}</div><div class="wkm-tx"><span class="tag">${esc(p[0])}</span><h3>${esc(p[1])}</h3><div class="wkm-d">${body}</div>${tech?`<h4>${esc(LL.tech||'')}</h4><div class="wkm-tags">${tech}</div>`:''}<div class="wkm-btns">${m.gh?`<a class="wkm-gh" href="${esc(m.gh)}" target="_blank" rel="noopener">${GH}<span>${esc(LL.gh||'GitHub')}</span></a>`:''}${m.url?`<a class="wkm-site" href="${esc(m.url)}" target="_blank" rel="noopener">${esc(LL.site||'')} <span aria-hidden="true">↗</span></a>`:''}</div></div></div>`;dlg._from=from;dlg.hidden=false;document.documentElement.style.overflow='hidden';dlg.querySelector('.wkm-x').focus()};document.addEventListener('click',e=>{const c=e.target.closest('.wk[data-i]');if(c){open(+c.dataset.i,c);return}if(!dlg.hidden&&e.target.closest('[data-x]'))close()});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!dlg.hidden){close();return}if((e.key==='Enter'||e.key===' ')&&e.target.matches&&e.target.matches('.wk[data-i]')){e.preventDefault();open(+e.target.dataset.i,e.target)}})}}"""
j = R(j, " $('works').innerHTML=L.work.items.map((p,i)=>`<article class=\"wk\"><div class=\"shot\">${shots[i]}</div><div class=\"tx\"><span class=\"tag\">${p[0]}</span><h3>${p[1]}</h3><p>${p[2]}</p></div></article>`).join('');",
      WORKS_JS)
j = R(j, " $('reviews').innerHTML=[1,2,3].map(()=>`<figure class=\"q\">${q}<blockquote>${L.rev.q}</blockquote><figcaption class=\"who\"><div class=\"av\"></div><div><b>${L.rev.name}</b><span>${L.rev.role}</span></div></figcaption></figure>`).join('');",
      " if($('reviews')){const rv=L.rev.items||[],ra=(S.media&&S.media.reviews)||[];const cards=rv.map((r,i)=>`<figure class=\"q\" style=\"border-style:solid\">${q}<blockquote>${esc(r[0])}</blockquote><figcaption class=\"who\">${ra[i]&&ra[i].img?`<img class=\"av\" src=\"${esc(ra[i].img)}\" alt=\"${esc(r[1])}\" style=\"object-fit:cover;border-style:solid\">`:`<div class=\"av\" style=\"border-style:solid;display:grid;place-items:center;font-weight:700;color:#8DB4FF;background:rgba(61,107,255,.18)\">${esc((r[1]||'?').trim().charAt(0).toUpperCase())}</div>`}<div><b>${esc(r[1])}</b><span>${esc(r[2])}</span></div></figcaption></figure>`);let set=[];if(cards.length){while(set.length<6)set=set.concat(cards)}const el=$('reviews');el.classList.add('rmq');el.innerHTML=`<div class=\"rtrack\" style=\"--rdur:${set.length*7}s\">${set.join('')}${set.join('').replace(/<figure /g,'<figure aria-hidden=\"true\" ')}</div>`}")
j = R(j, "sv.innerHTML=L.contact.opts.map(o=>`<option>${o}</option>`)", "sv.innerHTML=(PROD?L.contact.opts:L.contact.opts.slice(1)).map(o=>`<option>${o}</option>`)")
j = R(j, " $('fs').innerHTML=L.foot.s.map(s=>`<li><a href=\"#mahsulotlar\">${s}</a></li>`).join('');",
      " $('fs').innerHTML=PROD?L.foot.s.map(s=>`<li><a href=\"#mahsulotlar\">${esc(s)}</a></li>`).join(''):L.dev.items.map(d=>`<li><a href=\"#ishlab-chiqish\">${esc(d[0])}</a></li>`).join('');")
j = R(j, "<img src=\"img/mock/${im}.svg\" alt=\"\">", "<img src=\"${ST}img/mock/${im}.svg\" alt=\"\">")
j = R(j, "document.getElementById(go==='cons'?'aloqa':'mahsulotlar')", "document.getElementById(go==='cons'?'aloqa':(PROD?'mahsulotlar':'ishlab-chiqish'))")
j = R(j, "return['prod','prod'];", "return PROD?['prod','prod']:['dev','cons'];")
j = R(j, "setTimeout(()=>{ty.remove();const [k,go]=intent(q);addM(T[lang].bot.a[k],'b',go)},900)}",
      "const h=[...msgs.querySelectorAll('.cb-m:not(.cb-typing)')].slice(0,-1).slice(-8).map(e=>({r:e.classList.contains('u')?'u':'b',t:(e.firstChild&&e.firstChild.textContent)||''}));const t0=Date.now(),done=(k,go,tx)=>setTimeout(()=>{ty.remove();addM(tx||T[lang].bot.a[k]||T[lang].bot.a.def,'b',go)},Math.max(0,900-(Date.now()-t0)));\n  if(S.api&&S.api.chat)post(S.api.chat,{q,lang,h}).then(r=>r.ok?r.json():Promise.reject()).then(d=>done(d.key,d.ai&&d.key==='def'?null:d.go,d.text)).catch(()=>done(...intent(q)));else done(...intent(q))}")
j = R(j, "const keys=['prod','price','visit','cons'];$('cbQ').innerHTML='';T[lang].bot.q.forEach((t,i)=>{",
      "const keys=[PROD?'prod':'dev','price','visit','cons'];$('cbQ').innerHTML='';T[lang].bot.q.map((t,i)=>i===0&&!PROD?T[lang].bot.qDev:t).forEach((t,i)=>{")
j = R(j, "addM(T[lang].bot.a[k],'b',k==='price'?'cons':k)}", "addM(T[lang].bot.a[k],'b',k==='price'||k==='dev'?'cons':k)}")
j = R(j, "f.addEventListener('submit',e=>{e.preventDefault();ok.style.display='block';f.reset()});",
      """f.addEventListener('submit',e=>{e.preventDefault();const btn=f.querySelector('button[type=submit]'),fd=Object.fromEntries(new FormData(f));fd.lang=lang;
 btn.disabled=true;btn.textContent=T[lang].contact.sending;ok.style.display='none';
 post(S.api.lead,fd).then(r=>r.json().then(d=>({r,d}))).then(({r,d})=>{if(!r.ok||!d.ok)throw 0;ok.dataset.t='contact.ok';ok.textContent=T[lang].contact.ok;ok.style.display='block';f.reset()})
  .catch(()=>{ok.dataset.t='contact.err';ok.textContent=T[lang].contact.err;ok.style.display='block'})
  .finally(()=>{btn.disabled=false;btn.textContent=T[lang].contact.send})});""")
j = R(j, "$('devs').innerHTML=L.dev.items.map((d,i)=>`<div class=\"dl\">${ic[i]}", " $('devs').innerHTML=L.dev.items.map((d,i)=>`<div class=\"dl\">${ic[kindOf(i)]}")
j = R(j, "dss.forEach((d,k)=>d.classList.toggle('on',k===dI));dEl=0;runScene(dI)}", "const sc=kindOf(dI);dss.forEach((d,k)=>d.classList.toggle('on',k===sc));dEl=0;runScene(sc)}")
MQ_JS = r"""
// marquee: auto-scroll + drag/swipe sideways (reviews, projects)
(()=>{if(window.__rmqLoop)return;window.__rmqLoop=1;const SP=42,RMQ=matchMedia('(prefers-reduced-motion: reduce)').matches;let last=performance.now(),drag=null;
const clamp=(v,m)=>Math.max(-m,Math.min(m,v));
const st=t=>t._s||(t._s={x:0,h:0,d:0,r:0,g:0});
const tick=now=>{const dt=Math.min(.05,(now-last)/1000);last=now;document.querySelectorAll('.rmq .rtrack').forEach(t=>{const s=st(t),half=(t.scrollWidth+16)/2;if(!half||half<20)return;const m=t.parentElement,stop=s.h||s.d||RMQ||now<s.r||!!(m&&m.querySelector(':focus-visible'))||document.querySelector('.wkm:not([hidden])');if(s.g){const k=RMQ||Math.abs(s.g)<.5?s.g:s.g*(1-Math.exp(-dt*8));s.x+=k;s.g-=k}else if(!stop)s.x-=SP*dt;while(s.x<=-half)s.x+=half;while(s.x>0)s.x-=half;t.style.transform='translate3d('+s.x.toFixed(2)+'px,0,0)'});requestAnimationFrame(tick)};requestAnimationFrame(tick);
document.addEventListener('pointerover',e=>{if(e.pointerType!=='mouse')return;const m=e.target.closest&&e.target.closest('.rmq');if(m)m.querySelectorAll('.rtrack').forEach(t=>st(t).h=1)});
document.addEventListener('pointerout',e=>{if(e.pointerType!=='mouse')return;const m=e.target.closest&&e.target.closest('.rmq');if(m&&!(e.relatedTarget&&m.contains(e.relatedTarget)))m.querySelectorAll('.rtrack').forEach(t=>st(t).h=0)});
document.addEventListener('pointerdown',e=>{const m=e.target.closest&&e.target.closest('.rmq');if(!m||e.button>0)return;const t=m.querySelector('.rtrack');if(!t)return;drag={m,t,s:st(t),x0:e.clientX,y0:e.clientY,sx:st(t).x,mv:0,id:e.pointerId,v:0,px:e.clientX,pt:e.timeStamp}});
document.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;const dx=e.clientX-drag.x0,dy=e.clientY-drag.y0;if(!drag.mv){if(Math.abs(dx)<6)return;if(e.pointerType!=='mouse'&&Math.abs(dy)>Math.abs(dx)){drag=null;return}drag.mv=1;drag.s.d=1;drag.s.g=0;drag.m.classList.add('drag');try{drag.m.setPointerCapture(e.pointerId)}catch(_){}}const ms=e.timeStamp-drag.pt;if(ms>0){drag.v=.6*drag.v+.4*(e.clientX-drag.px)/ms;drag.px=e.clientX;drag.pt=e.timeStamp}drag.s.x=drag.sx+dx;e.preventDefault()},{passive:false});
const end=e=>{if(!drag||e.pointerId!==drag.id)return;if(drag.mv){drag.s.d=0;if(e.timeStamp-drag.pt<60)drag.s.g=clamp(drag.v*180,420);drag.s.r=performance.now()+1200;drag.m.classList.remove('drag');drag.m._nc=Date.now()}drag=null};
document.addEventListener('pointerup',end);document.addEventListener('pointercancel',end);
document.addEventListener('click',e=>{const m=e.target.closest&&e.target.closest('.rmq');if(m&&m._nc&&Date.now()-m._nc<350){e.stopPropagation();e.preventDefault()}},true);
document.addEventListener('dragstart',e=>{if(e.target.closest&&e.target.closest('.rmq'))e.preventDefault()});
// sensorli panel (yon tomonga yoki Shift bilan) va oldinga/orqaga tugmalari
['works','reviews'].forEach(id=>{const m=document.getElementById(id);if(!m)return;const track=()=>m.querySelector('.rtrack');
 m.addEventListener('wheel',e=>{const t=track(),dx=e.deltaX||(e.shiftKey?e.deltaY:0);if(!t||!dx||Math.abs(dx)<Math.abs(e.shiftKey?0:e.deltaY))return;e.preventDefault();const s=st(t);s.g=0;s.x-=dx*(e.deltaMode===1?16:1);s.r=performance.now()+1500},{passive:false});
 const nav=document.createElement('div');nav.className='rnav';nav.innerHTML=[[1,'M15 5l-7 7 7 7'],[-1,'M9 5l7 7-7 7']].map(([d,p])=>`<button type="button" data-d="${d}"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${p}"/></svg></button>`).join('');
 const L={uz:['Oldingisi','Keyingisi'],ru:['Назад','Вперёд'],en:['Previous','Next']},label=()=>nav.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-label',(L[document.documentElement.lang]||L.uz)[i]));label();window.addEventListener('saidex:lang',label);
 nav.addEventListener('click',e=>{const b=e.target.closest('button'),t=track();if(!b||!t||!t.firstElementChild)return;const s=st(t);s.g+=b.dataset.d*(t.firstElementChild.offsetWidth+16);s.r=performance.now()+5000});
 m.before(nav)});
})();
"""
j += MQ_JS
# Admin kiritgan matnlar HTML sifatida emas, matn sifatida chiqsin (XSS himoyasi)
SAFE_JS = [
    ('e.innerHTML=w.slice(0,-n).join(\' \')+\' <em class="hl">\'+w.slice(-n).join(\' \')+\'</em>\'', 'e.innerHTML=esc(w.slice(0,-n).join(\' \'))+\' <em class="hl">\'+esc(w.slice(-n).join(\' \'))+\'</em>\'', 1),
    ('<b>${L.nav.home}</b><span>${L.nav.homeP}</span>', '<b>${esc(L.nav.home)}</b><span>${esc(L.nav.homeP)}</span>', 1),
    ('<b>${L[k].eb}</b><span>${L[k].h}</span>', '<b>${esc(L[k].eb)}</b><span>${esc(L[k].h)}</span>', 1),
    ('L.mock.kb.map(c=>`<span>${c}</span>`)', 'L.mock.kb.map(c=>`<span>${esc(c)}</span>`)', 2),
    ('data-i="${i}">${c}<i></i></button>', 'data-i="${i}">${esc(c)}<i></i></button>', 1),
    ('<h3>${p[0]}</h3><p>${p[1]}</p><ul>${p[2].map(x=>`<li>${x}</li>`).join(\'\')}</ul><a href="#aloqa">${L.prod.demo} →</a>', '<h3>${esc(p[0])}</h3><p>${esc(p[1])}</p><ul>${p[2].map(x=>`<li>${esc(x)}</li>`).join(\'\')}</ul><a href="#aloqa">${esc(L.prod.demo)} →</a>', 1),
    ('<div><h3>${d[0]}</h3><p>${d[1]}</p></div></div>`', '<div><h3>${esc(d[0])}</h3><p>${esc(d[1])}</p></div></div>`', 1),
    ('`<li><b>${i+1}</b>${c}</li>`', '`<li><b>${i+1}</b>${esc(c)}</li>`', 1),
    ('<h3>${s[0]}</h3><p>${s[1]}</p><small>${s[2]}</small>', '<h3>${esc(s[0])}</h3><p>${esc(s[1])}</p><small>${esc(s[2])}</small>', 1),
    ('map(o=>`<option>${o}</option>`)', 'map(o=>`<option>${esc(o)}</option>`)', 1),
    ('<li><span>${x}</span><b>✓</b></li>', '<li><span>${esc(x)}</span><b>✓</b></li>', 1),
    ('<small>${p} ${L.mock.cur}</small></div><span>${m}% ${L.dev.sc.match}</span>', '<small>${p} ${esc(L.mock.cur)}</small></div><span>${m}% ${esc(L.dev.sc.match)}</span>', 1),
]
for a, b, c in SAFE_JS:
    j = R(j, a, b, count=c)
j = R(j, "secs=[['tashrif','visit'],", "secs=[...(S.hasPlans?[['tariflar','plans']]:[]),['tashrif','visit'],")
j = R(j, "L.contact.opts.slice(1)).map(o=>", "L.contact.opts.slice(1)).concat(L.plans.items.map(p=>`${p.name} (${p.now})`)).map(o=>")
(P / "static/js/site.js").write_text(j, encoding="utf-8")

# ---------- visit.js ----------
v = (D / "visit.js").read_text(encoding="utf-8")
v = R(v, "const L=()=>T[lng()];", "const L=()=>T[lng()];\nconst SX=window.SAIDEX||{},ST=SX.static||'/static/',PROD=!!SX.showProducts;")
v = R(v, "fetch('img/logo.svg')", "fetch(ST+'img/logo.svg')")
v = R(v, "tl.load('img/office/car.png')", "tl.load(ST+'img/office/car.png')")
v = R(v, "const prodScr=[-8.9,-6.7,-4.5,-2.3].map(z=>screen(1.9,1.2,10.17,z,-PI/2));",
      "const prodScr=PROD?[-8.9,-6.7,-4.5,-2.3].map(z=>screen(1.9,1.2,10.17,z,-PI/2)):[]; // \"Tayyor mahsulotlar\" devori")
v = R(v, "prodScr.forEach((s,i)=>{const it=W.prod.items[i],", "prodScr.forEach((s,i)=>{const it=W.prod.items[i];if(!it){drawLogo(s.x,s.c.width,s.c.height,'#0A1430',.5);s.t.needsUpdate=true;return}const ")
v = R(v, "projScr.forEach((s,i)=>{const it=W.work.items[i],", "projScr.forEach((s,i)=>{const it=W.work.items[i];if(!it){drawLogo(s.x,s.c.width,s.c.height,'#0A1430',.5);s.t.needsUpdate=true;return}const ")
v = R(v, "function menu(){showSay('host','d3',[[0,()=>go('prod')],[1,()=>go('proj')],", "function menu(){showSay('host',PROD?'d3':'d3np',[...(PROD?[[0,()=>go('prod')]]:[]),...(SX.hasProjects?[[1,()=>go('proj')]]:[]),")
# loyiha rasmi yuklangan bo'lsa 3D devordagi ekranda ham ko'rinadi
v = R(v, "x.fillStyle='#e6edff';rr(x,w*.58,80,w*.36,h-120,14);x.fill();", "x.fillStyle='#e6edff';rr(x,w*.58,80,w*.36,h-120,14);x.fill();const pim=projImg(i,s);if(pim){x.save();rr(x,w*.58,80,w*.36,h-120,14);x.clip();const r=Math.max(w*.36/pim.width,(h-120)/pim.height),iw=pim.width*r,ih=pim.height*r;x.drawImage(pim,w*.58+(w*.36-iw)/2,80+(h-120-ih)/2,iw,ih);x.restore()}else{")
v = R(v, "for(let k=0;k<4;k++){rr(x,w*.62,150+k*44,w*.28*(k%2?.7:1),22,7);x.fill()}", "for(let k=0;k<4;k++){rr(x,w*.62,150+k*44,w*.28*(k%2?.7:1),22,7);x.fill()}}")
v = R(v, "function redraw(){", "const PIMG={};function projImg(i){const m=((SX.media||{}).projects||[])[i];if(!m||!m.img)return null;if(PIMG[i]===undefined){PIMG[i]=null;const im=new Image();im.onload=()=>{PIMG[i]=im;redraw()};im.src=m.img}return PIMG[i]}\nfunction redraw(){")
left_img = re.findall(r"(?<!ST\+)['\"`]img/", v)
if left_img:
    sys.exit(f"visit.js da yangi rasm yo'llari bor: {left_img}")
(P / "static/js/visit.js").write_text(v, encoding="utf-8")
print("Tayyor. SSR qilinmagan matnlar:", len(left))

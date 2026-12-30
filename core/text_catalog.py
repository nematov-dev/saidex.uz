"""texts.json dagi matnlarni admin panel uchun bo'lim va tushunarli nom bilan tavsiflaydi."""

SECTIONS = {
    "meta": "SEO (Google)",
    "nav": "Menyu",
    "hero": "Bosh ekran",
    "mock": "Bosh ekran: namuna interfeyslar",
    "visit": "3D ofis",
    "prod": "Tayyor mahsulotlar",
    "dev": "Ishlab chiqish",
    "plans": "Tariflar",
    "proc": "Ish jarayoni",
    "work": "Loyihalar",
    "rev": "Mijozlar fikri",
    "contact": "Aloqa va forma",
    "foot": "Futer (sahifa osti)",
    "bot": "Chat yordamchi",
    "nf": "404 sahifa",
}

LABELS = {
    "meta.title": "Brauzer sarlavhasi (title)", "meta.desc": "Google uchun qisqa tavsif", "meta.kw": "Kalit so'zlar (vergul bilan)",
    "nav.home": "Menyu: Bosh sahifa", "nav.homeP": "Menyu: Bosh sahifa izohi", "nav.prod": "Mahsulotlar", "nav.dev": "Ishlab chiqish",
    "nav.visit": "3D ofis", "nav.work": "Loyihalar", "nav.rev": "Fikrlar", "nav.contact": "Aloqa", "nav.cta": "Bog'lanish tugmasi",
    "hero.h": "Katta sarlavha", "hero.lead": "Sarlavha ostidagi matn", "hero.b1": "Asosiy tugma (mahsulotlar yoqilganda)",
    "hero.b1dev": "Asosiy tugma", "hero.b2": "3D ofis tugmasi", "hero.chips": "Teglar",
    "mock.tabs": "Tablar nomi", "mock.url": "Namuna sayt manzili", "mock.sh": "Namuna sayt sarlavhasi", "mock.sp": "Namuna sayt matni",
    "mock.n1": "Namuna menyu 1", "mock.n2": "Namuna menyu 2", "mock.n3": "Namuna menyu 3", "mock.cart": "Namuna savat", "mock.cur": "Valyuta",
    "mock.sb": "Namuna tugma", "mock.bot": "Namuna bot nomi", "mock.st": "Namuna bot holati", "mock.b1": "Bot: 1-xabar", "mock.kb": "Bot tugmalari",
    "mock.b2": "Mijoz savoli", "mock.b3": "Bot javobi", "mock.ai": "AI assistent nomi", "mock.a1": "AI: mijoz savoli", "mock.a2": "AI: javob",
    "mock.inp": "Xabar maydoni", "mock.note": "Izoh",
    "prod.eb": "Kichik sarlavha", "prod.h": "Sarlavha", "prod.p": "Tavsif", "prod.demo": "Kartadagi havola", "prod.note": "Ostidagi izoh",
    "dev.eb": "Kichik sarlavha", "dev.h": "Sarlavha", "dev.p": "Tavsif", "dev.sc.log": "Integratsiya animatsiyasi qatorlari",
    "dev.sc.q": "AI qidiruv so'rovi", "dev.sc.match": "\"mos\" so'zi",
    "visit.eb": "Kichik sarlavha", "visit.h": "Sarlavha", "visit.p": "Tavsif", "visit.free": "Bepul konsultatsiya tugmasi", "visit.btn": "Ofisga kirish tugmasi",
    "visit.tip": "Izoh", "visit.list": "Tur bosqichlari (mahsulotlar yoqilganda)", "visit.listNp": "Tur bosqichlari", "visit.host": "Menejer nomi",
    "visit.you": "Mijoz nomi", "visit.d1": "Menejer: eshik oldida", "visit.d2": "Mijoz gapi", "visit.d3": "Menejer: qabulxonada (mahsulotlar yoqilganda)",
    "visit.d3np": "Menejer: qabulxonada", "visit.menu": "Qabulxona menyusi", "visit.sProd": "Mahsulotlar devori gapi", "visit.sProj": "Loyihalar devori gapi",
    "visit.sDev": "Dasturchilar bo'limi gapi", "visit.sCons": "Uchrashuv xonasi gapi", "visit.consBtn": "Uchrashuvga yozilish tugmasi",
    "visit.back": "Qaytish tugmasi", "visit.skip": "O'tkazib yuborish tugmasi", "visit.close": "Yopish tugmasi", "visit.noGL": "3D ochilmasa xabar",
    "visit.sign": "Devordagi yozuv",
    "plans.eb": "Kichik sarlavha", "plans.h": "Sarlavha", "plans.p": "Tavsif", "plans.sale": "Kupondagi 'Chegirma' so'zi", "plans.timer": "Soat yonidagi yozuv",
    "plans.d": "Soat: kun", "plans.hr": "Soat: soat", "plans.m": "Soat: daqiqa", "plans.s": "Soat: soniya", "plans.perks": "Bonuslar sarlavhasi",
    "plans.btn": "Tarif tugmasi", "plans.bot": "Chatbot narx javobidagi kirish so'zi", "plans.close": "Yopish tugmasi (ekran o'quvchi)",
    "proc.eb": "Kichik sarlavha", "proc.h": "Sarlavha", "proc.p": "Tavsif",
    "work.eb": "Kichik sarlavha", "work.h": "Sarlavha", "work.p": "Tavsif", "work.note": "Ostidagi izoh (loyiha yo'q bo'lsa)",
    "work.more": "Kartadagi 'Batafsil' yozuvi", "work.gh": "GitHub tugmasi matni", "work.site": "Havola tugmasi matni", "work.tech": "Texnologiyalar sarlavhasi", "work.close": "Yopish tugmasi (ekran o'quvchi)",
    "rev.eb": "Kichik sarlavha", "rev.h": "Sarlavha", "rev.p": "Tavsif", "rev.q": "Namuna fikr (fikr yo'q bo'lsa)", "rev.name": "Namuna ism",
    "rev.role": "Namuna lavozim", "rev.note": "Ostidagi izoh (fikr yo'q bo'lsa)",
    "contact.eb": "Kichik sarlavha", "contact.h": "Sarlavha", "contact.lead": "Tavsif", "contact.lead2": "Qo'shimcha matn", "contact.note": "Izoh",
    "contact.ft": "Forma sarlavhasi", "contact.name": "Ism maydoni", "contact.cont": "Telefon maydoni", "contact.co": "Kompaniya maydoni",
    "contact.coP": "Kompaniya maydoni namunasi", "contact.sv": "Tanlov maydoni", "contact.opts": "Tanlov variantlari (1-qatori mahsulot uchun)",
    "contact.ms": "Xabar maydoni", "contact.msP": "Xabar maydoni namunasi", "contact.send": "Yuborish tugmasi", "contact.sending": "Yuborilmoqda yozuvi",
    "contact.ok": "Muvaffaqiyatli yuborilganda", "contact.err": "Xato bo'lganda", "contact.tg": "Telegram yozuvi", "contact.ph": "Telefon yozuvi", "contact.site": "Sayt yozuvi",
    "contact.hours": "Ish vaqti yozuvi", "contact.addrL": "Manzil yozuvi",
    "contact.pl.telegram": "Kanal nomi: Telegram", "contact.pl.instagram": "Kanal nomi: Instagram", "contact.pl.phone": "Kanal nomi: Telefon",
    "contact.pl.whatsapp": "Kanal nomi: WhatsApp", "contact.pl.email": "Kanal nomi: Email", "contact.pl.website": "Kanal nomi: Sayt",
    "contact.pl.facebook": "Kanal nomi: Facebook", "contact.pl.youtube": "Kanal nomi: YouTube", "contact.pl.linkedin": "Kanal nomi: LinkedIn", "contact.pl.tiktok": "Kanal nomi: TikTok",
    "foot.about": "Kompaniya haqida", "foot.hs": "Mahsulotlar ustuni sarlavhasi", "foot.hsDev": "Xizmatlar ustuni sarlavhasi", "foot.hc": "Kompaniya ustuni sarlavhasi",
    "foot.hk": "Aloqa ustuni sarlavhasi", "foot.city": "Shahar",
    "bot.name": "Yordamchi nomi", "bot.st": "Holati", "bot.hi": "Pufakchadagi salom", "bot.greet": "Birinchi xabar", "bot.ph": "Yozish maydoni",
    "bot.q": "Tez savollar (mahsulotlar yoqilganda)", "bot.qDev": "1-tez savol (mahsulotlar o'chiq)", "bot.a.prod": "Javob: mahsulotlar",
    "bot.a.price": "Javob: narx", "bot.a.visit": "Javob: 3D ofis", "bot.a.cons": "Javob: konsultatsiya", "bot.a.dev": "Javob: ishlab chiqish",
    "bot.a.def": "Javob: boshqa savollar", "bot.go.visit": "Tugma: 3D ofis", "bot.go.cons": "Tugma: ariza", "bot.go.prod": "Tugma: mahsulotlar",
    "nf.title": "Brauzer sarlavhasi (title)", "nf.h": "Sarlavha", "nf.p": "Tavsif", "nf.sign": "Eshikdagi yozuv (qisqa)",
    "nf.home": "Bosh sahifa tugmasi", "nf.contact": "Aloqa tugmasi",
}

# Bular alohida jadvallarda boshqariladi (Xizmatlar, Ish bosqichlari, Loyihalar, Mahsulotlar)
SKIP = {"prod.items", "dev.items", "proc.steps", "work.items", "foot.s", "contact.tg", "contact.ph", "contact.site", "contact.note", "contact.hoursV", "contact.addrV", "foot.city", "work.note", "rev.note", "rev.q", "rev.name", "rev.role", "prod.note"}
ORDER = list(SECTIONS)


def leaves(lang_dict):
    """(key, value) juftlari: faqat matn va matnlar ro'yxati."""
    out = []

    def walk(d, prefix):
        for k, v in d.items():
            key = f"{prefix}.{k}" if prefix else k
            if key in SKIP:
                continue
            if isinstance(v, dict):
                walk(v, key)
            elif isinstance(v, str) or (isinstance(v, list) and all(isinstance(x, str) for x in v)):
                out.append((key, v))

    for sec in sorted(lang_dict, key=lambda s: ORDER.index(s) if s in ORDER else 99):
        walk({sec: lang_dict[sec]}, "")
    return out


def label_for(key):
    return LABELS.get(key, key)


def set_path(d, key, value):
    parts = key.split(".")
    for p in parts[:-1]:
        d = d.setdefault(p, {})
    d[parts[-1]] = value

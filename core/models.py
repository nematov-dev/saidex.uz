import re
from datetime import timedelta

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


def _safe_href(value):
    """Faqat xavfsiz havolalar: https/http, tel:, mailto: (javascript: va boshqalar emas)."""
    from django.core.exceptions import ValidationError

    v = (value or "").strip().lower()
    if v and not v.startswith(("https://", "http://", "tel:", "mailto:")):
        raise ValidationError("Havola https://, http://, tel: yoki mailto: bilan boshlanishi kerak.")


def _upload(folder):
    """Yuklangan rasmga tasodifiy nom: asl fayl nomi saqlanmaydi va taxmin qilinmaydi."""

    def make(instance, filename):
        import os
        import uuid

        ext = os.path.splitext(filename)[1].lower()[:8]
        return f"{folder}/{uuid.uuid4().hex}{ext}"

    make.__name__ = f"upload_{folder}"
    make.__qualname__ = make.__name__
    return make


upload_projects = _upload("projects")
upload_testimonials = _upload("testimonials")


class SiteSettings(models.Model):
    """Sayt sozlamalari: bitta yozuv (admin panelda tahrirlanadi)."""

    address = models.CharField("Manzil", max_length=200, blank=True, help_text="Aloqa bo'limida chiqadi. Bo'sh qolsa: O'zbekiston, Toshkent")
    work_hours = models.CharField("Ish vaqti", max_length=120, blank=True, help_text="Masalan: Du-Sha, 9:00-19:00")
    ai_enabled = models.BooleanField("AI chatbot yoqilgan", default=True, help_text="O'chirilsa chatbot oddiy tayyor javoblar bilan ishlaydi.")
    ai_notes = models.TextField(
        "AI uchun qo'shimcha ma'lumot", blank=True,
        help_text="Chatbot biladigan qo'shimcha faktlar: taxminiy narxlar, muddatlar, aksiyalar va h.k. Xizmatlar, loyihalar va kontaktlar saytdan avtomatik olinadi.",
    )
    show_products = models.BooleanField(
        "\"Tayyor mahsulotlar\" bo'limini ko'rsatish",
        default=False,
        help_text="Yoqilsa saytda va 3D ofisda mahsulotlar bo'limi chiqadi.",
    )
    google_verify = models.CharField("Google Search Console kodi", max_length=300, blank=True, help_text="\"HTML teg\" usulidagi kod yoki tegning o'zi. Saqlangach Search Console'da \"Tasdiqlash\" bosiladi.")
    yandex_verify = models.CharField("Yandex Webmaster kodi", max_length=300, blank=True, help_text="\"Meta teg\" usulidagi kod yoki tegning o'zi.")

    class Meta:
        verbose_name = "Sayt sozlamalari"
        verbose_name_plural = "Sayt sozlamalari"

    def __str__(self):
        return "Sayt sozlamalari"

    def save(self, *args, **kwargs):
        self.pk = 1
        for f in ("google_verify", "yandex_verify"):  # butun <meta ...> teg qo'yilsa, ichidan faqat kod olinadi
            m = re.search(r"""content=["']([^"']+)""", getattr(self, f))
            setattr(self, f, (m.group(1) if m else getattr(self, f)).strip())
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Ordered(models.Model):
    order = models.PositiveIntegerField("Tartib", default=0)
    is_active = models.BooleanField("Saytda ko'rinadi", default=True)

    class Meta:
        abstract = True
        ordering = ["order", "id"]


class Product(Ordered):
    """Tayyor mahsulot (CRM, Ombor, Kassa...). Hozircha bo'lim o'chiq."""

    name = models.CharField("Nomi", max_length=120)
    description = models.CharField("Qisqa tavsif", max_length=255)
    features = models.TextField("Imkoniyatlar", help_text="Har bir qatorga bittadan", blank=True)

    class Meta(Ordered.Meta):
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"

    def __str__(self):
        return self.name


class Project(Ordered):
    """Portfolio: qilingan ishlar."""

    ILLUSTRATIONS = [
        (1, "Veb-tizim paneli"),
        (2, "Mobil ilova"),
        (3, "Telegram Mini App"),
        (4, "Integratsiya sxemasi"),
        (5, "Veb-sayt"),
        (6, "Kassa tizimi"),
    ]
    category = models.CharField("Turi", max_length=60, help_text="Masalan: Veb-sayt, Telegram bot")
    title = models.CharField("Sarlavha", max_length=160)
    description = models.TextField("Tavsif")
    image = models.ImageField("Rasm (skrinshot)", upload_to=upload_projects, blank=True, help_text="Loyiha skrinshoti, 16:10 nisbat (masalan 1600x1000). Saytdagi kartada va 3D ofis devorida chiqadi.")
    illustration = models.PositiveSmallIntegerField("Chizma (rasm yuklanmasa)", choices=ILLUSTRATIONS, default=1)
    url = models.URLField("Havola", blank=True, help_text="Jonli sayt yoki bot havolasi (ixtiyoriy)")
    github = models.URLField("GitHub", blank=True, help_text="GitHub repozitoriy havolasi. Batafsil oynada GitHub tugmasi chiqadi.")
    details = models.TextField("Batafsil tavsif", blank=True, help_text="Loyihani bosganda ochiladigan oynada chiqadi. Har bir xususiyat yangi qatordan.")
    tech = models.CharField("Texnologiyalar", max_length=300, blank=True, help_text="Vergul bilan: Python, Django, PostgreSQL")

    class Meta(Ordered.Meta):
        verbose_name = "Loyiha"
        verbose_name_plural = "Loyihalar (portfolio)"

    def __str__(self):
        return self.title


class Testimonial(Ordered):
    quote = models.TextField("Fikr matni")
    author = models.CharField("Ism", max_length=120)
    role = models.CharField("Lavozimi, kompaniya", max_length=160, blank=True)
    avatar = models.ImageField("Rasm", upload_to=upload_testimonials, blank=True, help_text="Mijoz yoki kompaniya logosi, kvadrat. Bo'sh qolsa ismining bosh harfi chiqadi.")

    class Meta(Ordered.Meta):
        verbose_name = "Mijoz fikri"
        verbose_name_plural = "Mijozlar fikri"

    def __str__(self):
        return self.author


class Tariff(Ordered):
    """Sayt yasash tarifi (narx AQSH dollarida)."""

    name = models.CharField("Nomi", max_length=80)
    tagline = models.CharField("Qisqa tavsif", max_length=200, blank=True)
    price = models.PositiveIntegerField("Narxi, $", help_text="Chegirma davomidagi narx. Faqat raqam: 199")
    old_price = models.PositiveIntegerField(
        "Chegirmasiz narxi, $", null=True, blank=True,
        help_text="Ixtiyoriy. To'ldirilsa chegirma davomida ustidan chizilgan holda chiqadi, chegirma tugagach shu narx amal qiladi.",
    )
    price_note = models.CharField("Narx yonidagi izoh", max_length=80, blank=True, help_text="Masalan: bir martalik to'lov")
    features = models.TextField("Nimalar kiradi", blank=True, help_text="Har bir qatorga bittadan")
    limits = models.TextField("Nimalar kirmaydi", blank=True, help_text="Har bir qatorga bittadan")
    perks = models.TextField("Chegirma bonuslari", blank=True, help_text="Har bir qatorga bittadan. Faqat chegirma davomida ko'rinadi.")
    is_featured = models.BooleanField(
        "Asosiy tarif", default=False,
        help_text="Katta kartada chiqadi, bosh ekrandagi kupon va yon tomondagi soat ham shu tarif narxini ko'rsatadi.",
    )

    class Meta(Ordered.Meta):
        verbose_name = "Tarif"
        verbose_name_plural = "Tariflar"

    def __str__(self):
        return f"{self.name}: {self.price}$"

    def current_price(self, promo_active):
        return self.price if promo_active else (self.old_price or self.price)


class Promo(models.Model):
    """Chegirma muddati: bitta yozuv. Tugash vaqti barcha tashrif buyuruvchilar uchun bir xil."""

    enabled = models.BooleanField("Chegirma yoqilgan", default=True)
    starts_at = models.DateTimeField("Boshlanishi", default=timezone.now, help_text="Chegirmani qaytadan boshlash uchun bugungi sana va vaqtni qo'ying.")
    days = models.PositiveSmallIntegerField(
        "Necha kun davom etadi", default=30, validators=[MinValueValidator(1), MaxValueValidator(365)],
        help_text="Masalan 30 yozsangiz, soat boshlanish vaqtidan 30 kunni orqaga sanaydi.",
    )
    hero_text = models.CharField("Kupondagi matn", max_length=90, blank=True, help_text="Bosh ekrandagi kuponda tarif nomi ostida chiqadi.")
    show_hero = models.BooleanField("Bosh ekrandagi kupon", default=True)
    show_side = models.BooleanField("Yon tomondagi soat", default=True)

    class Meta:
        verbose_name = "Chegirma"
        verbose_name_plural = "Chegirma"

    def __str__(self):
        return "Chegirma"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @property
    def ends_at(self):
        return self.starts_at + timedelta(days=self.days)

    @property
    def active(self):
        return self.enabled and self.starts_at <= timezone.now() < self.ends_at


class Lead(models.Model):
    """Aloqa formasidan kelgan ariza."""

    STATUS = [("new", "Yangi"), ("work", "Jarayonda"), ("done", "Yakunlangan"), ("spam", "Spam")]
    name = models.CharField("Ism", max_length=120)
    contact = models.CharField("Telefon / Telegram", max_length=120)
    company = models.CharField("Kompaniya", max_length=200, blank=True)
    service = models.CharField("Nima kerak", max_length=200, blank=True)
    message = models.TextField("Xabar", blank=True)
    lang = models.CharField("Til", max_length=5, blank=True)
    status = models.CharField("Holat", max_length=10, choices=STATUS, default="new")
    note = models.TextField("Ichki izoh", blank=True)
    telegram_sent = models.BooleanField("Telegramga yuborildi", default=False)
    ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField("Vaqti", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Ariza"
        verbose_name_plural = "Arizalar"

    def __str__(self):
        return f"{self.name} ({self.contact})"


class ChatLog(models.Model):
    """Chat yordamchiga berilgan savollar (nimalar so'ralayotganini bilish uchun)."""

    question = models.CharField("Savol", max_length=500)
    intent = models.CharField("Aniqlangan mavzu", max_length=20)
    answer = models.TextField("Javob", blank=True)
    ai = models.BooleanField("AI javobi", default=False)
    lang = models.CharField("Til", max_length=5)
    created_at = models.DateTimeField("Vaqti", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Chat savoli"
        verbose_name_plural = "Chat savollari"

    def __str__(self):
        return self.question[:60]


class ContactLink(Ordered):
    """Aloqa kanallari: Telegram, Instagram, telefon, sayt, email va boshqalar."""

    PLATFORMS = [
        ("telegram", "Telegram"),
        ("instagram", "Instagram"),
        ("phone", "Telefon"),
        ("whatsapp", "WhatsApp"),
        ("email", "Email"),
        ("website", "Sayt"),
        ("facebook", "Facebook"),
        ("youtube", "YouTube"),
        ("linkedin", "LinkedIn"),
        ("tiktok", "TikTok"),
    ]
    platform = models.CharField("Turi", max_length=20, choices=PLATFORMS)
    label = models.CharField("Nomi (sarlavha)", max_length=60, blank=True, help_text="Bo'sh qolsa turi yoziladi, masalan: Instagram")
    value = models.CharField("Ko'rinadigan qiymat", max_length=120, help_text="Masalan: @saidex_uz, +998 90 123 45 67, saidex.uz")
    url = models.CharField("Havola", max_length=255, blank=True, validators=[_safe_href], help_text="Bo'sh qolsa avtomatik: t.me/..., instagram.com/..., tel:...")
    show_in_contact = models.BooleanField("Aloqa bo'limida", default=True)
    show_in_footer = models.BooleanField("Futerda", default=True)

    class Meta(Ordered.Meta):
        verbose_name = "Aloqa kanali"
        verbose_name_plural = "Aloqa kanallari"

    def __str__(self):
        return f"{self.get_platform_display()}: {self.value}"

    @property
    def title(self):
        return self.label or self.get_platform_display()

    @property
    def href(self):
        if self.url:
            return self.url
        v = self.value.strip()
        handle = v.lstrip("@")
        digits = "".join(c for c in v if c.isdigit())
        return {
            "telegram": f"https://t.me/{handle}",
            "instagram": f"https://instagram.com/{handle}",
            "phone": "tel:+" + digits,
            "whatsapp": f"https://wa.me/{digits}",
            "email": f"mailto:{v}",
            "website": v if v.startswith("http") else f"https://{v}",
            "facebook": f"https://facebook.com/{handle}",
            "youtube": f"https://youtube.com/@{handle}",
            "linkedin": f"https://linkedin.com/company/{handle}",
            "tiktok": f"https://tiktok.com/@{handle}",
        }[self.platform]

    @property
    def external(self):
        return self.platform not in ("phone", "email")


class Service(Ordered):
    """"Buyurtma asosida ishlab chiqish" ro'yxati (chapdagi animatsiya bilan)."""

    KINDS = [(1, "Veb-sayt (kod yozilishi animatsiyasi)"), (2, "Telegram bot (chat animatsiyasi)"), (3, "Integratsiya (sxema animatsiyasi)"), (4, "AI (aqlli qidiruv animatsiyasi)")]
    title = models.CharField("Nomi", max_length=120)
    description = models.TextField("Tavsif")
    kind = models.PositiveSmallIntegerField("Belgi va animatsiya", choices=KINDS, default=1)

    class Meta(Ordered.Meta):
        verbose_name = "Xizmat"
        verbose_name_plural = "Xizmatlar (ishlab chiqish)"

    def __str__(self):
        return self.title


class ProcessStep(Ordered):
    title = models.CharField("Bosqich nomi", max_length=80)
    text = models.TextField("Tavsif")
    badge = models.CharField("Ostidagi belgi", max_length=60, blank=True, help_text="Masalan: Bepul")

    class Meta(Ordered.Meta):
        verbose_name = "Ish bosqichi"
        verbose_name_plural = "Ish jarayoni bosqichlari"

    def __str__(self):
        return self.title


class SiteText(models.Model):
    """Saytdagi har bir matn (sarlavhalar, tugmalar, chatbot javoblari, 3D ofis gaplari...)."""

    key = models.CharField("Kalit", max_length=80, unique=True, editable=False)
    section = models.CharField("Bo'lim", max_length=40, editable=False)
    label = models.CharField("Qayerda", max_length=160, editable=False)
    is_list = models.BooleanField("Ro'yxat", default=False, editable=False)
    value = models.TextField("Matn", blank=True)
    position = models.PositiveIntegerField(default=0, editable=False)

    class Meta:
        ordering = ["position"]
        verbose_name = "Sayt matni"
        verbose_name_plural = "Sayt matnlari"

    def __str__(self):
        return self.label


class Visit(models.Model):
    """Saytga bitta tashrif. static/js/stats.js yuboradi, hisobot: admin > Analitika. IP manzil saqlanmaydi."""

    key = models.CharField(max_length=36, unique=True, editable=False)
    visitor = models.CharField("Mehmon", max_length=36, db_index=True, editable=False)
    created_at = models.DateTimeField("Kirgan vaqti", default=timezone.now, db_index=True)
    last_seen = models.DateTimeField("Oxirgi faollik", default=timezone.now, db_index=True)
    source = models.CharField("Manba", max_length=40, default="direct")
    kind = models.CharField("Manba turi", max_length=5, blank=True, choices=[("ad", "Reklama"), ("bio", "Profil havolasi")])
    campaign = models.CharField("Kampaniya", max_length=100, blank=True)
    ad = models.CharField("E'lon", max_length=100, blank=True)
    referrer = models.CharField("Qaysi sahifadan", max_length=200, blank=True)
    device = models.CharField("Qurilma", max_length=10, blank=True)
    os = models.CharField("Tizim", max_length=20, blank=True)
    browser = models.CharField("Brauzer", max_length=30, blank=True)
    country = models.CharField("Davlat", max_length=2, blank=True)
    city = models.CharField("Shahar", max_length=80, blank=True)
    lang = models.CharField("Til", max_length=5, blank=True)
    seconds = models.PositiveIntegerField("Faol vaqt (soniya)", default=0)
    scroll = models.PositiveSmallIntegerField("Sahifaning necha foizini ko'rdi", default=0)
    sections = models.JSONField("Bo'limlar", default=dict, blank=True)
    actions = models.JSONField("Harakatlar", default=dict, blank=True)
    lead = models.ForeignKey(Lead, verbose_name="Ariza", null=True, blank=True, on_delete=models.SET_NULL, related_name="visits")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Tashrif"
        verbose_name_plural = "Tashriflar"

    def __str__(self):
        return f"{self.who}, {timezone.localtime(self.created_at):%d.%m.%Y %H:%M}"

    @property
    def who(self):
        """Ism faqat ariza qoldirganda ma'lum bo'ladi."""
        return self.lead.name if self.lead else f"Mehmon {self.visitor[:4].upper()}"

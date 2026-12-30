"""Saidex sayti sozlamalari.

Barcha maxfiy va muhitga bog'liq qiymatlar .env faylidan o'qiladi (.env.example ga qarang).
"""
import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).lower() in ("1", "true", "yes", "on")


def env_list(name, default=""):
    return [x.strip() for x in os.environ.get(name, default).split(",") if x.strip()]


SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-key-change-me")
DEBUG = env_bool("DEBUG", False)  # kompyuterda .env da DEBUG=True
if not DEBUG and SECRET_KEY.startswith("dev-only"):
    from django.core.exceptions import ImproperlyConfigured

    raise ImproperlyConfigured("Serverda .env faylida SECRET_KEY berilishi shart")
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")
if DEBUG:
    # Kompyuterda ishlaganda: istalgan manzil (localhost, 127.0.0.1, lokal tarmoq IP) va port bilan ochilsin
    ALLOWED_HOSTS = ["*"]
    CSRF_TRUSTED_ORIGINS += [f"{s}://{h}:{p}" for s in ("http", "https") for h in ("localhost", "127.0.0.1", "0.0.0.0") for p in (8000, 8001, 8080, 3000, 5000)]
    CSRF_TRUSTED_ORIGINS += ["http://localhost", "http://127.0.0.1"]
# Saytning yagona rasmiy manzili: canonical, sitemap va robots.txt shundan yasaladi, www. ham shunga yo'naltiriladi.
# DEBUG da bo'sh: kompyuterda ochilgan manzil ishlatiladi.
SITE_URL = "" if DEBUG else f"https://{os.environ.get('DOMAIN') or 'saidex.uz'}"
CSRF_FAILURE_VIEW = "core.views.csrf_failure"

INSTALLED_APPS = [
    "unfold",  # chiroyli admin panel dizayni
    "modeltranslation",  # django.contrib.admin dan oldin turishi shart
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "axes",  # admin panelga parol taxmin qilishdan himoya
    "core",
]

MIDDLEWARE = [
    "core.middleware.CanonicalHostMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "core.middleware.SecurityHeadersMiddleware",
    "axes.middleware.AxesMiddleware",  # oxirida turishi kerak
]

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",  # birinchi turishi kerak
    "django.contrib.auth.backends.ModelBackend",
]
# 5 marta noto'g'ri parol: shu IP 1 soatga bloklanadi
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = 1  # soat
AXES_LOCKOUT_PARAMETERS = ["ip_address"]
AXES_RESET_ON_SUCCESS = True
AXES_CLIENT_IP_CALLABLE = "core.netutil.client_ip"
AXES_LOCKOUT_TEMPLATE = "core/lockout.html"

ROOT_URLCONF = "saidex.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "saidex.wsgi.application"

# Ma'lumotlar bazasi: PostgreSQL (.env dagi POSTGRES_* qiymatlari).
# Ular berilmasa DATABASE_URL, u ham bo'lmasa SQLite (faqat sinov uchun).
if os.environ.get("POSTGRES_DB"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ["POSTGRES_DB"],
            "USER": os.environ.get("POSTGRES_USER", "postgres"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": 600,
        }
    }
else:
    DATABASES = {
        "default": dj_database_url.config(
            default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}", conn_max_age=600
        )
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Tillar: o'zbek (asosiy), rus, ingliz. URL: /  /ru/  /en/
LANGUAGE_CODE = "uz"
LANGUAGES = [("uz", "O'zbekcha"), ("ru", "Русский"), ("en", "English")]
MODELTRANSLATION_DEFAULT_LANGUAGE = "uz"
MODELTRANSLATION_FALLBACK_LANGUAGES = ("uz",)
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
# Rasmlarni Django o'zi bersin (nginx media papkasini o'qiy olmasa). Kam trafik uchun yetarli.
SERVE_MEDIA = env_bool("SERVE_MEDIA", False)
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        if DEBUG
        else "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Kesh bazada: limitlar barcha gunicorn workerlari uchun bitta va qayta ishga tushganda yo'qolmaydi.
# Jadval: python manage.py createcachetable (entrypoint.sh va run.bat o'zi bajaradi)
CACHES = {"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache", "LOCATION": "saidex_cache"}}

# Admin panel manzili: /panel/
ADMIN_URL = os.environ.get("ADMIN_URL", "panel").strip("/")

# Aloqa formasi arizalari shu Telegram chatga yuboriladi (@BotFather dan token oling).
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# Chatbot: Google Gemini (kalit faqat .env da). Model bo'sh bo'lsa gemini-3.5-flash-lite.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_DAILY_LIMIT = int(os.environ.get("GEMINI_DAILY_LIMIT", "1000"))  # butun sayt bo'yicha kunlik so'rovlar

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_HSTS_SECONDS = 31536000  # brauzer saytni 1 yil faqat HTTPS orqali ochadi
    SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
    SESSION_COOKIE_AGE = 60 * 60 * 12  # admin sessiyasi 12 soat

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"core": {"handlers": ["console"], "level": "INFO"}},
}

# ---------- Admin panel dizayni (django-unfold) ----------
from django.templatetags.static import static  # noqa: E402
from django.urls import reverse_lazy  # noqa: E402

UNFOLD = {
    "SITE_TITLE": "Saidex admin",
    "SITE_HEADER": "Saidex",
    "SITE_SUBHEADER": "Sayt boshqaruvi",
    "SITE_URL": "/",
    "SITE_SYMBOL": "dashboard",
    "SITE_LOGO": {"light": lambda request: static("img/logo-navy.svg"), "dark": lambda request: static("img/logo.svg")},
    "SITE_ICON": lambda request: static("img/favicon.svg"),
    "SITE_FAVICONS": [{"rel": "icon", "type": "image/svg+xml", "href": lambda request: static("img/favicon.svg")}],
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "DASHBOARD_CALLBACK": "core.admin_dashboard.dashboard_callback",
    "BORDER_RADIUS": "10px",
    "COLORS": {
        "primary": {
            "50": "#eef3ff", "100": "#dbe5ff", "200": "#bcd0ff", "300": "#8db4ff", "400": "#6a91ff",
            "500": "#3d6bff", "600": "#2753e8", "700": "#1f42c4", "800": "#1f3b7a", "900": "#13285c", "950": "#0a1430",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {"title": "Asosiy", "items": [
                {"title": "Bosh sahifa", "icon": "dashboard", "link": reverse_lazy("admin:index")},
                {"title": "Analitika", "icon": "monitoring", "link": reverse_lazy("admin:core_visit_analytics")},
                {"title": "Arizalar", "icon": "inbox", "link": reverse_lazy("admin:core_lead_changelist"),
                 "badge": "core.admin_dashboard.new_leads_badge"},
                {"title": "Chat savollari", "icon": "forum", "link": reverse_lazy("admin:core_chatlog_changelist")},
            ]},
            {"title": "Sayt mazmuni", "items": [
                {"title": "Sayt matnlari", "icon": "translate", "link": reverse_lazy("admin:core_sitetext_changelist")},
                {"title": "Tariflar", "icon": "sell", "link": reverse_lazy("admin:core_tariff_changelist")},
                {"title": "Chegirma muddati", "icon": "timer", "link": reverse_lazy("admin:core_promo_change", args=[1])},
                {"title": "Xizmatlar", "icon": "design_services", "link": reverse_lazy("admin:core_service_changelist")},
                {"title": "Ish jarayoni", "icon": "timeline", "link": reverse_lazy("admin:core_processstep_changelist")},
                {"title": "Loyihalar", "icon": "work", "link": reverse_lazy("admin:core_project_changelist")},
                {"title": "Mijozlar fikri", "icon": "reviews", "link": reverse_lazy("admin:core_testimonial_changelist")},
                {"title": "Tayyor mahsulotlar", "icon": "inventory_2", "link": reverse_lazy("admin:core_product_changelist")},
            ]},
            {"title": "Aloqa va sozlamalar", "items": [
                {"title": "Aloqa kanallari", "icon": "contact_phone", "link": reverse_lazy("admin:core_contactlink_changelist")},
                {"title": "Sayt sozlamalari", "icon": "settings", "link": reverse_lazy("admin:core_sitesettings_change", args=[1])},
                {"title": "Foydalanuvchilar", "icon": "people", "link": reverse_lazy("admin:auth_user_changelist")},
                {"title": "Guruhlar", "icon": "group", "link": reverse_lazy("admin:auth_group_changelist")},
            ]},
        ],
    },
}

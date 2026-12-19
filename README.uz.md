# Saidex sayti (Django)

saidex.uz sayti: dizayn bilan bir xil (animatsiyalar, 3D ofis, chatbot, 3 til), ustiga admin panel, arizalar bazasi va Telegram xabarnoma.

## Tez ishga tushirish (Windows)

1. Python 3.11+ va PostgreSQL o'rnatilgan bo'lsin. `.env` faylida `POSTGRES_PASSWORD` ga PostgreSQL (postgres foydalanuvchisi) parolini yozing. `saidex` bazasi avtomatik yaratiladi.
2. Papkada `run.bat` ni ikki marta bosing. U virtual muhit yaratadi, kutubxonalarni o'rnatadi, bazani tayyorlaydi va saytni ochadi.
3. Brauzerda: http://127.0.0.1:8000/ (ruscha `/ru/`, inglizcha `/en/`).
4. Admin panel: http://127.0.0.1:8000/panel/ . Login va parol `.env` dagi `ADMIN_USERNAME` / `ADMIN_PASSWORD` dan birinchi ishga tushirishda yaratiladi. Parolni keyin admin panelning o'zida almashtirsa bo'ladi.

Qo'lda ishga tushirish:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py ensure_db
python manage.py migrate
python manage.py ensure_admin
python manage.py runserver
```

## Admin panel (`/panel/`)

Chiroyli admin panel (django-unfold). Bosh sahifasida arizalar statistikasi, oxirgi 7 kun grafigi va so'nggi arizalar.

| Bo'lim | Nima qiladi |
|---|---|
| **Arizalar** | Aloqa formasidan kelganlar. Holat: yangi / jarayonda / yakunlangan / spam. Yangi arizalar soni menyuda ko'rinadi. |
| **Chat savollari** | Chatbotga nima yozishyapti. |
| **Sayt matnlari** | Saytdagi HAR BIR matn: sarlavhalar, tugmalar, forma, chatbot javoblari, 3D ofisdagi menejer gaplari, SEO. Bo'lim bo'yicha filtr va qidiruv bor. |
| **Xizmatlar** | "Buyurtma asosida ishlab chiqish" ro'yxati, har biriga belgi va animatsiya tanlanadi. |
| **Ish jarayoni** | "Qanday ishlaymiz" bosqichlari. |
| **Loyihalar** | Portfolio kartalari va 3D ofisdagi chap devor ekranlari. Rasm yuklasangiz rasm, bo'lmasa chizma chiqadi. |
| **Mijozlar fikri** | Bo'sh bo'lsa dizayndagi namuna kartalar chiqadi. |
| **Tayyor mahsulotlar** | Hozir saytda o'chiq. Sayt sozlamalarida yoqiladi. |
| **Aloqa kanallari** | Telegram, Instagram, telefon, WhatsApp, email, sayt, Facebook, YouTube, LinkedIn, TikTok. Qo'shing, tartibini o'zgartiring, aloqa bo'limida yoki futerda ko'rsatishni tanlang. Havola avtomatik yasaladi. |
| **Sayt sozlamalari** | Manzil, ish vaqti, "Tayyor mahsulotlar" bo'limini yoqish/o'chirish. |

Har bir matn UZ / RU / EN tablarida tarjima qilinadi. Tarjima bo'sh qolsa o'zbekchasi, matn bo'sh qolsa standart matn ko'rsatiladi.

Birinchi `migrate` paytida barcha matnlar, xizmatlar, bosqichlar, namuna loyihalar va aloqa kanallari avtomatik yuklanadi. Dizayndan yangi matn qo'shilsa: `python manage.py sync_content` (o'zgartirganlaringizga tegmaydi).

## Telegram xabarnoma

1. @BotFather da bot yarating, tokenni oling.
2. Botga yozing (yoki guruhga qo'shing) va chat ID ni oling (masalan @userinfobot orqali).
3. `.env` faylida:
   ```
   TELEGRAM_BOT_TOKEN=123456:ABC...
   TELEGRAM_CHAT_ID=123456789
   ```
Har bir yangi ariza shu chatga keladi va admin paneldagi "Arizalar"da saqlanadi.

## PostgreSQL

`.env` da `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`. `python manage.py ensure_db` bazani yaratadi, `migrate` jadvallarni. `POSTGRES_DB` bo'sh bo'lsa SQLite ishlatiladi (faqat sinov uchun).

## Serverga chiqarish (Docker)

Serverda Docker o'rnatilgan, 80/443 portlar ochiq, `saidex.uz` va `www.saidex.uz` domenlari server IP siga yo'naltirilgan bo'lsin.

```
git clone https://github.com/nematov-dev/saidex.uz.git
cd saidex.uz
cp .env.production.example .env
nano .env        # DOMAIN, SECRET_KEY, POSTGRES_PASSWORD, ADMIN_USERNAME, ADMIN_PASSWORD, TELEGRAM_*
docker compose up -d --build
```

Uchta konteyner ishga tushadi: PostgreSQL, Django (Gunicorn) va Caddy. Caddy HTTPS sertifikatini o'zi oladi. Birinchi ishga tushishda jadvallar yaratiladi va admin foydalanuvchi qo'shiladi.

Yangilash: `git pull && docker compose up -d --build`. Loglar: `docker compose logs -f web`. Baza nusxasi: `docker compose exec db pg_dump -U saidex saidex > backup.sql`.

## Tuzilma

```
saidex/            sozlamalar, url'lar
core/              modellar, admin, view'lar, API, Telegram
  content_sync.py      matnlarni bazaga yuklash (migrate dan keyin avtomatik)
  text_catalog.py      matnlarning admin paneldagi nomlari
  content/texts.json   saytdagi barcha matnlar (UZ/RU/EN)
templates/core/    index.html (sahifa), _products.html (mahsulotlar bo'limi), _icon.html (aloqa belgilari)
templates/admin/   index.html (admin bosh sahifasi)
static/            css/site.css, js/site.js, js/visit.js (3D ofis), lib/three.min.js, img/
tools/sync_design.py   dizayn papkasidan yangilash (Node.js kerak)
Dockerfile, docker-compose.yml, deploy/   serverga chiqarish
```

URL'lar: `/` `/ru/` `/en/` sahifa, `/panel/` (admin), `/api/lead/` (ariza), `/api/chat/` (chatbot), `/sitemap.xml`, `/robots.txt`.

Testlar: `python manage.py test`

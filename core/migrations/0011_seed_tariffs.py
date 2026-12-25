"""Boshlang'ich tariflar va 30 kunlik chegirma (bir marta qo'shiladi, keyin admin paneldan boshqariladi)."""
from django.db import migrations

SIMPLE = {
    "uz": {
        "name": "Oddiy sayt",
        "tagline": "Kompaniyangiz yoki xizmatingiz haqida ma'lumot beradigan sayt",
        "price_note": "bir martalik to'lov",
        "features": "Siz bergan ma'lumotlar asosida tayyorlanadi\nServer uchun pul to'lanmaydi\nTelefon va kompyuterda qulay ochiladi",
        "limits": "Topshirilgandan keyin ma'lumotlar o'zgartirilmaydi\nAriza qabul qilish va admin panel yo'q",
    },
    "ru": {
        "name": "Простой сайт",
        "tagline": "Сайт с информацией о вашей компании или услуге",
        "price_note": "разовая оплата",
        "features": "Делаем на основе ваших материалов\nЗа сервер платить не нужно\nУдобно открывается на телефоне и компьютере",
        "limits": "После сдачи информация не меняется\nБез приёма заявок и админ-панели",
    },
    "en": {
        "name": "Simple site",
        "tagline": "A site that presents your company or service",
        "price_note": "one-time payment",
        "features": "Built from the information you provide\nNo server fees\nWorks well on phones and computers",
        "limits": "Content does not change after handover\nNo request form or admin panel",
    },
}
PRO = {
    "uz": {
        "name": "Professional sayt",
        "tagline": "Mijozlardan ariza oladigan va o'zingiz boshqaradigan sayt",
        "features": "Saytdan kelgan arizalar sizga yetib boradi\nAdmin panel: ma'lumotlarni o'zingiz qo'shib turasiz\nIstalgan turdagi funksiyalarni qo'shib beramiz",
        "perks": "1 yillik server to'lovi bizdan\nDomen to'lovi ham bizdan",
    },
    "ru": {
        "name": "Профессиональный сайт",
        "tagline": "Сайт, который принимает заявки и которым вы управляете сами",
        "features": "Заявки с сайта приходят вам\nАдмин-панель: добавляете информацию сами\nДобавим функции любого типа",
        "perks": "Сервер на 1 год оплачиваем мы\nДомен тоже оплачиваем мы",
    },
    "en": {
        "name": "Professional site",
        "tagline": "A site that collects customer requests and that you manage yourself",
        "features": "Requests from the site reach you\nAdmin panel: add content yourself\nWe add any kind of feature you need",
        "perks": "We pay for 1 year of server\nWe pay for the domain too",
    },
}
HERO = {"uz": "Server va domen to'lovi bizdan", "ru": "Сервер и домен оплачиваем мы", "en": "Server and domain paid by us"}


def _cols(data):
    out = {f"{f}_{lang}": v for lang, row in data.items() for f, v in row.items()}
    out.update(data["uz"])  # asosiy ustun = o'zbekcha
    return out


def forwards(apps, schema_editor):
    Tariff, Promo = apps.get_model("core", "Tariff"), apps.get_model("core", "Promo")
    if not Tariff.objects.exists():
        Tariff.objects.create(order=0, price=49, **_cols(SIMPLE))
        Tariff.objects.create(order=1, price=199, is_featured=True, **_cols(PRO))
    if not Promo.objects.exists():
        Promo.objects.create(id=1, days=30, **_cols({lang: {"hero_text": v} for lang, v in HERO.items()}))


class Migration(migrations.Migration):
    dependencies = [("core", "0010_tariffs")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]

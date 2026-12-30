from django.test import TestCase

from .models import Lead, SiteSettings


class SiteTests(TestCase):
    def test_pages(self):
        for url, text in [("/", "Biznes uchun IT"), ("/ru/", "Создаём"), ("/en/", "<html lang=\"en\">")]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200)
            self.assertContains(r, text)

    def test_products_hidden_by_default(self):
        self.assertNotContains(self.client.get("/"), 'id="mahsulotlar"')
        s = SiteSettings.load()
        s.show_products = True
        s.save()
        self.assertContains(self.client.get("/"), 'id="mahsulotlar"')

    def test_lead(self):
        r = self.client.post("/api/lead/", {"name": "Ali", "contact": "+998901234567"}, content_type="application/json")
        self.assertEqual(r.json(), {"ok": True})
        self.assertEqual(Lead.objects.count(), 1)
        r = self.client.post("/api/lead/", {"name": ""}, content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_chat(self):
        r = self.client.post("/api/chat/", {"q": "narxi qancha", "lang": "uz"}, content_type="application/json")
        self.assertEqual(r.json()["key"], "price")
        r = self.client.post("/api/chat/", {"q": "CRM bormi", "lang": "uz"}, content_type="application/json")
        self.assertEqual(r.json()["key"], "dev")  # mahsulotlar bo'limi o'chiq


class AdminContentTests(TestCase):
    def test_seeded_and_editable(self):
        from .models import ContactLink, SiteText

        self.assertTrue(SiteText.objects.filter(key="hero.h").exists())
        self.assertTrue(ContactLink.objects.filter(platform="instagram").exists())
        t = SiteText.objects.get(key="hero.h")
        t.value_uz = "Yangi sarlavha"
        t.save()
        self.assertContains(self.client.get("/"), "Yangi sarlavha")
        ContactLink.objects.create(platform="email", value="info@saidex.uz")
        self.assertContains(self.client.get("/"), "mailto:info@saidex.uz")


class DynamicSectionsTests(TestCase):
    def test_sections_hidden_without_entries(self):
        from .models import Project, Testimonial

        r = self.client.get("/")
        self.assertNotContains(r, 'id="loyihalar"')
        self.assertNotContains(r, 'id="fikrlar"')
        Project.objects.create(category="Veb-sayt", title="Test loyiha", description="Tavsif")
        Testimonial.objects.create(quote="Zo'r ishlashdi", author="Ali Valiyev", role="Direktor")
        r = self.client.get("/")
        self.assertContains(r, 'id="loyihalar"')
        self.assertContains(r, 'id="fikrlar"')
        self.assertContains(r, "Ali Valiyev")


class ChatAiFallbackTests(TestCase):
    def test_chat_without_key_uses_ready_answer(self):
        from django.test import override_settings
        with override_settings(GEMINI_API_KEY=""):
            r = self.client.post("/api/chat/", data='{"q":"narxi qancha","lang":"uz","h":[{"r":"b","t":"Salom"}]}', content_type="application/json")
        d = r.json()
        self.assertTrue(d["ok"])
        self.assertFalse(d["ai"])
        self.assertEqual(d["key"], "price")
        self.assertTrue(d["text"])

    def test_seo_head(self):
        r = self.client.get("/ru/")
        html = r.content.decode()
        self.assertIn('application/ld+json', html)
        self.assertIn('name="keywords"', html)
        self.assertIn('og:locale" content="ru_RU"', html)


class SecurityTests(TestCase):
    def test_spoofed_forwarded_for_is_ignored(self):
        from django.test import RequestFactory

        from .netutil import client_ip

        rf = RequestFactory()
        r = rf.get("/", HTTP_X_FORWARDED_FOR="1.2.3.4", REMOTE_ADDR="10.0.0.9")
        self.assertEqual(client_ip(r), "10.0.0.9")
        r = rf.get("/", HTTP_X_REAL_IP="5.6.7.8", REMOTE_ADDR="127.0.0.1")
        self.assertEqual(client_ip(r), "5.6.7.8")
        r = rf.get("/", HTTP_X_REAL_IP="abc", REMOTE_ADDR="127.0.0.1")
        self.assertEqual(client_ip(r), "127.0.0.1")

    def test_lead_rate_limit_not_bypassed_by_header(self):
        for i in range(5):
            r = self.client.post("/api/lead/", {"name": "A", "contact": "1"}, content_type="application/json",
                                 HTTP_X_FORWARDED_FOR=f"9.9.9.{i}")
            self.assertEqual(r.status_code, 200)
        r = self.client.post("/api/lead/", {"name": "A", "contact": "1"}, content_type="application/json",
                             HTTP_X_FORWARDED_FOR="9.9.9.99")
        self.assertEqual(r.status_code, 429)

    def test_bad_ip_header_does_not_break_form(self):
        r = self.client.post("/api/lead/", {"name": "A", "contact": "1"}, content_type="application/json",
                             HTTP_X_REAL_IP="not-an-ip")
        self.assertEqual(r.status_code, 200)

    def test_foreign_origin_rejected(self):
        from django.test import override_settings

        with override_settings(DEBUG=False, ALLOWED_HOSTS=["saidex.uz", "testserver"]):
            r = self.client.post("/api/chat/", {"q": "salom"}, content_type="application/json", HTTP_ORIGIN="https://evil.example")
            self.assertEqual(r.status_code, 403)
            r = self.client.post("/api/chat/", {"q": "salom"}, content_type="application/json", HTTP_ORIGIN="https://saidex.uz")
            self.assertEqual(r.status_code, 200)

    def test_robots_hides_admin(self):
        from django.conf import settings

        self.assertNotIn(settings.ADMIN_URL, self.client.get("/robots.txt").content.decode())

    def test_headers(self):
        r = self.client.get("/")
        self.assertIn("frame-ancestors 'none'", r["Content-Security-Policy"])
        self.assertIn("camera=()", r["Permissions-Policy"])

    def test_admin_lockout(self):
        from django.conf import settings
        from django.contrib.auth.models import User

        User.objects.create_superuser("boss", "", "Right-Pass-123")
        url = f"/{settings.ADMIN_URL}/login/"
        for _ in range(5):
            self.client.post(url, {"username": "boss", "password": "wrong"})
        r = self.client.post(url, {"username": "boss", "password": "Right-Pass-123"})
        self.assertEqual(r.status_code, 429)
        self.assertContains(r, "bloklandi", status_code=429)

    def test_admin_login_works(self):
        from django.conf import settings
        from django.contrib.auth.models import User

        User.objects.create_superuser("boss", "", "Right-Pass-123")
        r = self.client.post(f"/{settings.ADMIN_URL}/login/", {"username": "boss", "password": "Right-Pass-123"})
        self.assertEqual(r.status_code, 302)

    def test_contact_link_rejects_javascript(self):
        from django.core.exceptions import ValidationError

        from .models import ContactLink

        c = ContactLink(platform="website", value="x", url="javascript:alert(1)")
        with self.assertRaises(ValidationError):
            c.full_clean()

    def test_upload_names_are_random(self):
        from .models import upload_projects

        name = upload_projects(None, "Mening Loyiham.PNG")
        self.assertTrue(name.startswith("projects/") and name.endswith(".png"))
        self.assertNotIn("Loyiham", name)


class TariffTests(TestCase):
    def test_seeded_in_three_languages(self):
        for url, name, price in [("/", "Professional sayt", "199$"), ("/ru/", "Профессиональный сайт", "199$"), ("/en/", "Professional site", "$199")]:
            r = self.client.get(url)
            self.assertContains(r, 'id="tariflar"')
            p = r.context["L"]["plans"]["items"][1]
            self.assertEqual((p["name"], p["price"]), (name, price))
            self.assertIn(price, r.context["L"]["bot"]["a"]["price"])

    def test_countdown_follows_days_from_admin(self):
        from datetime import timedelta

        from .models import Promo

        promo = Promo.objects.get()
        promo.days = 10
        promo.save()
        b = self.client.get("/").context["bootstrap"]["promo"]
        self.assertAlmostEqual((b["end"] - b["now"]) / 86400000, 10, places=1)
        self.assertEqual(promo.ends_at, promo.starts_at + timedelta(days=10))

    def test_ended_promo_restores_price_and_hides_bonus(self):
        from datetime import timedelta

        from django.utils import timezone

        from .models import Promo, Tariff

        Tariff.objects.filter(price=199).update(old_price=350)
        Promo.objects.update(starts_at=timezone.now() - timedelta(days=31))
        r = self.client.get("/")
        self.assertIsNone(r.context["bootstrap"]["promo"])
        self.assertNotContains(r, 'id="cpn"')
        self.assertNotContains(r, 'id="pclock"')
        p = r.context["L"]["plans"]["items"][1]
        self.assertEqual((p["now"], p["perks"]), ("350$", []))

    def test_section_hidden_without_tariffs(self):
        from .models import Tariff

        Tariff.objects.update(is_active=False)
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, 'id="tariflar"')
        self.assertIsNone(r.context["bootstrap"]["promo"])

    def test_ai_knows_prices(self):
        from . import ai, texts

        self.assertIn("Professional sayt: 199$", ai.build_prompt(texts.build(), "uz"))

    def test_admin_pages(self):
        from django.conf import settings
        from django.contrib.auth.models import User

        from .models import Tariff

        self.client.force_login(User.objects.create_superuser("boss", "", "Right-Pass-123"), backend="django.contrib.auth.backends.ModelBackend")
        for path in ("tariff/", f"tariff/{Tariff.objects.first().pk}/change/", "promo/1/change/"):
            self.assertEqual(self.client.get(f"/{settings.ADMIN_URL}/core/{path}").status_code, 200)


class NotFoundTests(TestCase):
    def test_page_in_three_languages(self):
        for url, text, home in [("/yoq/", "Bunday sahifa topilmadi", 'href="/"'), ("/ru/net/", "Такой страницы нет", 'href="/ru/"'),
                                ("/en/a/b", "Back to the home page", 'href="/en/"')]:
            r = self.client.get(url)
            self.assertContains(r, text, status_code=404)
            self.assertContains(r, home, status_code=404)

    def test_text_editable_in_admin_and_admin_url_hidden(self):
        from django.conf import settings

        from .models import SiteText

        t = SiteText.objects.get(key="nf.h")
        t.value_uz = "Adashdingiz"
        t.save()
        r = self.client.get("/yoq-sahifa")
        self.assertContains(r, "Adashdingiz", status_code=404)
        self.assertNotContains(r, f"/{settings.ADMIN_URL}", status_code=404)

    def test_api_and_files_get_short_answer(self):
        r = self.client.get("/api/yoq/")
        self.assertEqual((r.status_code, r.content), (404, b"404"))


UA_IG = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/22B83 Instagram 380.0.0.28.104"
UA_PC = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"


class AnalyticsTests(TestCase):
    KEY = "a" * 32

    def stat(self, ua=UA_IG, **kw):
        d = {"k": self.KEY, "v": "b" * 32, "q": "", "r": "", "t": 5, "s": {"top": 5}, "a": {}, "l": "uz", **{k: v for k, v in kw.items() if not k.startswith("HTTP_")}}
        return self.client.post("/api/stat/", d, content_type="application/json", HTTP_USER_AGENT=ua, **{k: v for k, v in kw.items() if k.startswith("HTTP_")})

    def test_sources(self):
        from .analytics import detect_source

        cases = [
            (("?utm_source=instagram&utm_medium=target&utm_campaign=r1", "https://l.instagram.com/", UA_IG), ("instagram", "ad", "r1", "")),
            (("?utm_source=ig&utm_medium=paid", "", UA_PC), ("instagram", "ad", "", "")),
            (("?utm_source=instagram&utm_medium=profil", "", UA_IG), ("instagram", "bio", "", "")),
            (("?utm_source=ig&utm_medium=social&utm_content=link_in_bio", "", UA_IG), ("instagram", "bio", "", "link_in_bio")),
            (("?fbclid=x", "", UA_IG), ("instagram", "", "", "")),
            (("?fbclid=x", "", UA_PC), ("meta", "", "", "")),
            (("", "https://www.google.com/", UA_PC), ("google", "", "", "")),
            (("", "android-app://org.telegram.messenger/", UA_PC), ("telegram", "", "", "")),
            (("", "https://kun.uz/news", UA_PC), ("kun.uz", "", "", "")),
            (("", "https://saidex.uz/ru/", UA_PC), ("direct", "", "", "")),
            (("", "", UA_PC), ("direct", "", "", "")),
        ]
        for args, want in cases:
            self.assertEqual(detect_source(*args, "www.saidex.uz"), want, args)

    def test_record_and_merge(self):
        from .models import Visit

        self.stat(q="?utm_source=instagram&utm_medium=target", HTTP_CF_IPCOUNTRY="UZ")
        self.stat(t=40, s={"top": 10, "tariflar": 30, "begona": 9}, a={"visit3d": 1, "<b>": 1, "plan:Start": 1})
        self.stat(t=7, s={"top": 6})  # kechikkan so'rov kamaytirmaydi
        v = Visit.objects.get()
        self.assertEqual((v.source, v.kind, v.country, v.device, v.seconds), ("instagram", "ad", "UZ", "mobile", 40))
        self.assertEqual(v.sections, {"top": 10, "tariflar": 30})
        self.assertEqual(v.actions, {"visit3d": 1, "plan:Start": 1})

    def test_ignored(self):
        from django.contrib.auth.models import User

        from .models import Visit

        self.stat(ua="Mozilla/5.0 (compatible; Googlebot/2.1)")
        self.stat(k="yomon kalit")
        with self.settings(ALLOWED_HOSTS=["saidex.uz", "testserver"]):
            self.stat(HTTP_ORIGIN="https://boshqa.uz")
        self.client.post("/api/stat/", "[1]", content_type="application/json", HTTP_USER_AGENT=UA_PC)
        self.client.force_login(User.objects.create_superuser("adm", password="x"))
        self.stat()
        self.assertEqual(Visit.objects.count(), 0)

    def test_lead_link_and_page(self):
        from django.contrib.auth.models import User
        from django.urls import reverse

        from .models import Visit

        self.stat(q="?utm_source=instagram&utm_medium=target&utm_campaign=yangi-yil")
        self.client.cookies["sx_v"] = self.KEY
        self.client.post("/api/lead/", {"name": "Ali", "contact": "+998901234567"}, content_type="application/json")
        lead = Lead.objects.get()
        self.assertEqual(Visit.objects.get().lead, lead)
        url = reverse("admin:core_visit_analytics")
        self.assertEqual(self.client.get(url).status_code, 302)  # kirmaganlarga yopiq
        self.client.force_login(User.objects.create_superuser("adm", password="x"))
        for q in ("", "?davr=bugun", "?davr=30&manba=instagram|ad", "?davr=kecha", "?davr=xato&manba=x"):
            self.assertEqual(self.client.get(url + q).status_code, 200, q)
        r = self.client.get(url)
        self.assertContains(r, "Instagram reklama")
        self.assertContains(r, "yangi-yil")
        self.assertContains(self.client.get(reverse("admin:core_lead_change", args=[lead.pk])), "Instagram reklama, kampaniya: yangi-yil")
        self.assertEqual(self.client.get(reverse("admin:core_visit_changelist")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:core_visit_change", args=[Visit.objects.get().pk])).status_code, 200)


class SeoTests(TestCase):
    def test_lists_rendered_without_js(self):
        from .models import Project, Testimonial

        Project.objects.create(category="Veb-sayt", title="Test loyiha", description="Loyiha tavsifi")
        Testimonial.objects.create(quote="Zo'r", author="Ali Valiyev", role="Direktor")
        html = self.client.get("/").content.decode().split('id="saidex-texts"')[0].split("<body>")[1]
        for text in ("Test loyiha", "Loyiha tavsifi", "Ali Valiyev", "Telegram botlar", 'class="step"', 'class="pl main"', 'href="/ru/" hreflang="ru"', 'href="/en/" hreflang="en"'):
            self.assertIn(text, html)

    def test_canonical_is_fixed_and_www_redirects(self):
        with self.settings(ALLOWED_HOSTS=["*"]):
            r = self.client.get("/ru/", headers={"host": "boshqa.uz"})
            self.assertContains(r, '<link rel="canonical" href="https://saidex.uz/ru/">')
            r = self.client.get("/ru/?utm_source=ig", headers={"host": "www.saidex.uz"})
            self.assertEqual((r.status_code, r["Location"]), (301, "https://saidex.uz/ru/?utm_source=ig"))
        self.assertContains(self.client.get("/robots.txt"), "Sitemap: https://saidex.uz/sitemap.xml")

    def test_favicon(self):
        self.assertEqual(self.client.get("/favicon.ico").status_code, 302)

    def test_verification_codes(self):
        self.assertNotContains(self.client.get("/"), "site-verification")
        s = SiteSettings.load()
        s.google_verify = '<meta name="google-site-verification" content="AbC_123" />'
        s.save()
        self.assertContains(self.client.get("/"), '<meta name="google-site-verification" content="AbC_123">')

    def test_jsonld(self):
        import json as j
        import re

        raw = re.search(r'ld\+json">(.*?)</script>', self.client.get("/").content.decode(), re.S).group(1)
        org, site, _ = j.loads(raw)["@graph"]
        self.assertEqual((site["name"], site["alternateName"][-1], site["url"]), ("Saidex", "saidex.uz", "https://saidex.uz/"))
        self.assertEqual(org["url"], "https://saidex.uz/")

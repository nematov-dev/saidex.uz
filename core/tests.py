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

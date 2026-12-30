from urllib.parse import urlsplit

from django.conf import settings
from django.http import HttpResponsePermanentRedirect


class CanonicalHostMiddleware:
    """www.saidex.uz -> saidex.uz (301): Google bitta saytni ikkita nusxa deb hisoblamasligi uchun."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.SITE_URL and request.method in ("GET", "HEAD"):
            host = request.META.get("HTTP_HOST", "").split(":")[0].lower()
            if host == "www." + urlsplit(settings.SITE_URL).hostname:
                return HttpResponsePermanentRedirect(settings.SITE_URL + request.get_full_path())
        return self.get_response(request)


class SecurityHeadersMiddleware:
    """Qo'shimcha xavfsizlik sarlavhalari.

    CSP faqat xavfsiz qismlar bilan: sayt inline skript va tashqi shriftlardan foydalanadi, shuning uchun
    script-src cheklanmagan. Bu qism saytni boshqa saytga joylash, <base> va plaginlar orqali hujumni yopadi.
    """

    CSP = "frame-ancestors 'none'; base-uri 'self'; object-src 'none'; form-action 'self'"
    PERMISSIONS = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.headers.setdefault("Content-Security-Policy", self.CSP)
        response.headers.setdefault("Permissions-Policy", self.PERMISSIONS)
        return response

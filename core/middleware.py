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

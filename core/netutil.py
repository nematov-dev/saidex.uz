"""Mijoz IP manzilini ishonchli aniqlash.

Sayt nginx ortida, web konteyner faqat 127.0.0.1 da tinglaydi. nginx Cloudflare'ning haqiqiy
mijoz IP manzilini (CF-Connecting-IP, faqat Cloudflare IP'laridan) $remote_addr ga qo'yadi va
X-Real-IP sarlavhasi bilan uzatadi. X-Forwarded-For ga ishonilmaydi: uni mijoz o'zi yozishi mumkin.
"""
import ipaddress


def client_ip(request):
    for raw in (request.META.get("HTTP_X_REAL_IP"), request.META.get("REMOTE_ADDR")):
        try:
            return str(ipaddress.ip_address((raw or "").strip()))
        except ValueError:
            continue
    return None

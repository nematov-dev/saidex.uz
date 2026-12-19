"""Admin bosh sahifasi: arizalar statistikasi va tezkor havolalar."""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from .models import ChatLog, Lead, Project, SiteSettings, Testimonial


def new_leads_badge(request):
    n = Lead.objects.filter(status="new").count()
    return str(n) if n else ""


def dashboard_callback(request, context):
    now = timezone.localtime()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week = today - timedelta(days=6)
    days = [week + timedelta(days=i) for i in range(7)]
    counts = [Lead.objects.filter(created_at__gte=d, created_at__lt=d + timedelta(days=1)).count() for d in days]
    peak = max(counts) or 1
    site = SiteSettings.load()
    context.update({
        "kpis": [
            {"title": "Yangi arizalar", "value": Lead.objects.filter(status="new").count(), "url": reverse("admin:core_lead_changelist") + "?status__exact=new"},
            {"title": "Bugun", "value": Lead.objects.filter(created_at__gte=today).count(), "url": reverse("admin:core_lead_changelist")},
            {"title": "Oxirgi 7 kun", "value": sum(counts), "url": reverse("admin:core_lead_changelist")},
            {"title": "Chat savollari (7 kun)", "value": ChatLog.objects.filter(created_at__gte=week).count(), "url": reverse("admin:core_chatlog_changelist")},
        ],
        "chart": [{"day": d.strftime("%d.%m"), "n": n, "h": max(4, int(n / peak * 140))} for d, n in zip(days, counts)],
        "recent": Lead.objects.all()[:6],
        "content": [
            {"title": "Loyihalar", "value": Project.objects.filter(is_active=True).count(), "url": reverse("admin:core_project_changelist")},
            {"title": "Mijozlar fikri", "value": Testimonial.objects.filter(is_active=True).count(), "url": reverse("admin:core_testimonial_changelist")},
            {"title": "Tayyor mahsulotlar", "value": "Yoqilgan" if site.show_products else "O'chiq", "url": reverse("admin:core_sitesettings_change", args=[1])},
        ],
    })
    return context

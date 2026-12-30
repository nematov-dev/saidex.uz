from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.urls import path
from django.utils import timezone
from django.utils.html import format_html
from modeltranslation.admin import TabbedTranslationAdmin
from unfold.admin import ModelAdmin
from unfold.decorators import display
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from . import admin_analytics
from .analytics import source_label
from .models import ChatLog, ContactLink, Lead, ProcessStep, Product, Project, Promo, Service, SiteSettings, SiteText, Tariff, Testimonial, Visit

admin.site.site_header = "Saidex boshqaruv paneli"
admin.site.site_title = "Saidex admin"
admin.site.index_title = "Sayt boshqaruvi"


class TrAdmin(ModelAdmin, TabbedTranslationAdmin):
    """Unfold dizayni + UZ/RU/EN tablari."""

    warn_unsaved_form = True


class OrderedAdmin(TrAdmin):
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    list_filter_submit = True


# ---------- foydalanuvchilar (Unfold ko'rinishida) ----------
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


# ---------- sozlamalar ----------
@admin.register(SiteSettings)
class SiteSettingsAdmin(TrAdmin):
    fieldsets = (
        ("Bo'limlar", {"fields": ("show_products",), "description": "\"Tayyor mahsulotlar\" hali tayyor emas, shuning uchun o'chiq."}),
        ("AI chatbot (Gemini)", {"fields": ("ai_enabled", "ai_notes"), "description": "API kalit serverdagi .env faylida (GEMINI_API_KEY). Limitlar: bitta foydalanuvchi 10 daqiqada 15 ta, kuniga 60 ta savol."}),
        ("Aloqa bo'limi", {"fields": ("address", "work_hours"), "description": "Telefon, Telegram, Instagram: chapdagi \"Aloqa kanallari\" bo'limida."}),
        ("Google va Yandex qidiruvi", {"fields": ("google_verify", "yandex_verify"), "description": "Sayt egasi ekaningizni tasdiqlash uchun."}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ContactLink)
class ContactLinkAdmin(OrderedAdmin):
    list_display = ("platform_badge", "value", "link", "show_in_contact", "show_in_footer", "order", "is_active")
    list_editable = ("show_in_contact", "show_in_footer", "order", "is_active")
    list_display_links = ("platform_badge", "value")
    fields = ("platform", "value", "label", "url", "show_in_contact", "show_in_footer", "order", "is_active")

    @display(description="Turi", label=True)
    def platform_badge(self, obj):
        return obj.get_platform_display()

    @admin.display(description="Havola")
    def link(self, obj):
        return format_html('<a href="{}" target="_blank" class="text-primary-600">{}</a>', obj.href, obj.href)


# ---------- matnlar ----------
@admin.register(SiteText)
class SiteTextAdmin(TrAdmin):
    list_display = ("label", "section_badge", "preview")
    list_filter = ("section",)
    list_filter_submit = True
    search_fields = ("label", "key", "value_uz", "value_ru", "value_en")
    readonly_fields = ("section", "label", "key", "hint")
    fields = ("section", "label", "hint", "value")
    list_per_page = 50

    @display(description="Bo'lim", label=True)
    def section_badge(self, obj):
        return obj.section

    @admin.display(description="Matn (UZ)")
    def preview(self, obj):
        v = (obj.value_uz or "").replace("\n", " · ")
        return v[:90] + ("…" if len(v) > 90 else "")

    @admin.display(description="Yo'riqnoma")
    def hint(self, obj):
        if obj.is_list:
            return "Ro'yxat: har bir qatorga bittadan yozing."
        return "Bo'sh qoldirsangiz, standart matn chiqadi."

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Service)
class ServiceAdmin(OrderedAdmin):
    list_display = ("title", "kind", "order", "is_active")
    fields = ("title", "description", "kind", "order", "is_active")


@admin.register(ProcessStep)
class ProcessStepAdmin(OrderedAdmin):
    list_display = ("title", "badge", "order", "is_active")
    fields = ("title", "text", "badge", "order", "is_active")


@admin.register(Project)
class ProjectAdmin(OrderedAdmin):
    list_display = ("thumb", "title", "category", "order", "is_active")
    list_display_links = ("thumb", "title")
    search_fields = ("title", "category", "description")
    fields = ("category", "title", "description", "details", "tech", "image", "illustration", "github", "url", "order", "is_active")

    @admin.display(description="Rasm")
    def thumb(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:44px;width:70px;object-fit:cover;border-radius:8px">', obj.image.url)
        return format_html('<span style="opacity:.6">{}</span>', obj.get_illustration_display())


@admin.register(Testimonial)
class TestimonialAdmin(OrderedAdmin):
    list_display = ("author", "role", "order", "is_active")
    search_fields = ("author", "role", "quote")
    fields = ("quote", "author", "role", "avatar", "order", "is_active")


@admin.register(Product)
class ProductAdmin(OrderedAdmin):
    list_display = ("name", "description", "order", "is_active")
    fields = ("name", "description", "features", "order", "is_active")


# ---------- tariflar va chegirma ----------
@admin.register(Tariff)
class TariffAdmin(OrderedAdmin):
    list_display = ("name", "price", "old_price", "is_featured", "order", "is_active")
    list_editable = ("price", "old_price", "order", "is_active")
    fields = ("name", "tagline", ("price", "old_price"), "price_note", "features", "limits", "perks", "is_featured", "order", "is_active")


@admin.register(Promo)
class PromoAdmin(TrAdmin):
    readonly_fields = ("state",)
    fieldsets = (
        ("Muddat", {"fields": ("enabled", "starts_at", "days", "state")}),
        ("Saytda ko'rinishi", {"fields": ("hero_text", "show_hero", "show_side"), "description": "Narxlar va bonuslar \"Tariflar\" bo'limida."}),
    )

    @admin.display(description="Holati")
    def state(self, obj):
        if not obj or not obj.pk:
            return "-"
        end = timezone.localtime(obj.ends_at).strftime("%d.%m.%Y %H:%M")
        if not obj.enabled:
            return "O'chirilgan"
        if obj.active:
            return f"Ishlayapti, {end} da tugaydi"
        if obj.starts_at > timezone.now():
            return f"Hali boshlanmagan, {end} da tugaydi"
        return f"Tugagan ({end})"

    def has_add_permission(self, request):
        return not Promo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


# ---------- arizalar ----------
@admin.register(Lead)
class LeadAdmin(ModelAdmin):
    list_display = ("created_at", "name", "contact", "service", "status_badge", "telegram_sent", "lang")
    list_filter = ("status", "lang", "telegram_sent", "created_at")
    list_filter_submit = True
    search_fields = ("name", "contact", "company", "message")
    readonly_fields = ("name", "contact", "company", "service", "message", "lang", "ip", "telegram_sent", "created_at", "came_from")
    fieldsets = (
        ("Ariza", {"fields": ("created_at", "name", "contact", "company", "service", "message", "came_from")}),
        ("Ishlov", {"fields": ("status", "note")}),
        ("Texnik", {"fields": ("lang", "ip", "telegram_sent"), "classes": ["collapse"]}),
    )
    date_hierarchy = "created_at"
    actions = ["mark_work", "mark_done", "mark_spam"]

    @display(description="Holat", label={"Yangi": "info", "Jarayonda": "warning", "Yakunlangan": "success", "Spam": "danger"})
    def status_badge(self, obj):
        return obj.get_status_display()

    def has_add_permission(self, request):
        return False

    @admin.display(description="Qayerdan kelgan")
    def came_from(self, obj):
        v = obj.visits.first()
        if not v:
            return "Noma'lum"
        return source_label(v.source, v.kind) + (f", kampaniya: {v.campaign}" if v.campaign else "")

    @admin.action(description="Jarayonda deb belgilash")
    def mark_work(self, request, qs):
        qs.update(status="work")

    @admin.action(description="Yakunlangan deb belgilash")
    def mark_done(self, request, qs):
        qs.update(status="done")

    @admin.action(description="Spam deb belgilash")
    def mark_spam(self, request, qs):
        qs.update(status="spam")


@admin.register(ChatLog)
class ChatLogAdmin(ModelAdmin):
    list_display = ("created_at", "question", "intent", "ai", "lang")
    list_filter = ("ai", "intent", "lang")
    readonly_fields = ("question", "answer", "intent", "ai", "lang", "created_at")
    search_fields = ("question",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


# ---------- tashriflar ----------
@admin.register(Visit)
class VisitAdmin(ModelAdmin):
    list_display = ("created_at", "who_", "source_", "place_", "device_", "time_", "path_")
    list_filter = ("source", "kind", "country", "device", "lang", "created_at")
    list_filter_submit = True
    list_select_related = ("lead",)
    search_fields = ("campaign", "ad", "city", "lead__name", "lead__contact")
    date_hierarchy = "created_at"
    fieldsets = (
        ("Kim va qachon", {"fields": ("created_at", "last_seen", "who_", "lead", "place_", "device_", "os", "browser", "lang")}),
        ("Qayerdan keldi", {"fields": ("source_", "campaign", "ad", "referrer")}),
        ("Saytda nima qildi", {"fields": ("time_", "scroll", "path_", "actions_")}),
    )

    def get_urls(self):
        return [path("analitika/", self.admin_site.admin_view(self.analytics), name="core_visit_analytics")] + super().get_urls()

    def analytics(self, request):
        if not self.has_view_permission(request):
            raise PermissionDenied
        ctx = {**self.admin_site.each_context(request), "title": "Analitika", **admin_analytics.build(request.GET)}
        return render(request, "admin/analytics.html", ctx)

    @admin.display(description="Kim")
    def who_(self, obj):
        return obj.who

    @display(description="Manba", label=True)
    def source_(self, obj):
        return source_label(obj.source, obj.kind)

    @admin.display(description="Joyi")
    def place_(self, obj):
        return admin_analytics.place(obj.country, obj.city)

    @admin.display(description="Qurilma")
    def device_(self, obj):
        return admin_analytics.DEVICES.get(obj.device, "-")

    @admin.display(description="Saytda turdi", ordering="seconds")
    def time_(self, obj):
        return admin_analytics.duration(obj.seconds)

    @admin.display(description="Ko'rgan bo'limlari")
    def path_(self, obj):
        return admin_analytics.path_text(obj.sections) or "-"

    @admin.display(description="Harakatlari")
    def actions_(self, obj):
        return ", ".join(admin_analytics.action_label(k) for k in obj.actions) or "-"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

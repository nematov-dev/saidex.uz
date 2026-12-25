from modeltranslation.translator import TranslationOptions, register

from .models import ContactLink, ProcessStep, Product, Project, Promo, Service, SiteSettings, SiteText, Tariff, Testimonial


@register(SiteSettings)
class SiteSettingsTR(TranslationOptions):
    fields = ("address", "work_hours")


@register(Product)
class ProductTR(TranslationOptions):
    fields = ("name", "description", "features")


@register(Project)
class ProjectTR(TranslationOptions):
    fields = ("category", "title", "description", "details")


@register(Testimonial)
class TestimonialTR(TranslationOptions):
    fields = ("quote", "role")


@register(ContactLink)
class ContactLinkTR(TranslationOptions):
    fields = ("label",)


@register(Service)
class ServiceTR(TranslationOptions):
    fields = ("title", "description")


@register(ProcessStep)
class ProcessStepTR(TranslationOptions):
    fields = ("title", "text", "badge")


@register(Tariff)
class TariffTR(TranslationOptions):
    fields = ("name", "tagline", "price_note", "features", "limits", "perks")


@register(Promo)
class PromoTR(TranslationOptions):
    fields = ("hero_text",)


@register(SiteText)
class SiteTextTR(TranslationOptions):
    fields = ("value",)

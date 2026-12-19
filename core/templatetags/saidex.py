from django import template
from django.utils.html import escape
from django.utils.safestring import mark_safe

from core.texts import lookup

register = template.Library()


@register.simple_tag(takes_context=True)
def t(context, key, h2=False):
    """Matnni serverda chiqaradi (SEO va birinchi ko'rinish uchun); JS keyin xuddi shu matnni qo'yadi."""
    value = lookup(context["L"], key)
    if not h2:
        return value
    # h2 sarlavhalarida oxirgi 1-2 so'z gradient bilan ajratiladi (JS dagi apply() bilan bir xil)
    words = value.split(" ")
    n = 2 if len(words) > 3 else 1
    return mark_safe(escape(" ".join(words[:-n])) + ' <em class="hl">' + escape(" ".join(words[-n:])) + "</em>")


@register.filter
def get_item(d, key):
    return d.get(key, "")

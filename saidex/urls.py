from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path, re_path
from django.views.static import serve

from core import views

handler404 = "core.views.not_found"

urlpatterns = [
    path(f"{settings.ADMIN_URL}/", admin.site.urls),  # admin panel: /panel/
    path("api/lead/", views.api_lead, name="api_lead"),
    path("api/chat/", views.api_chat, name="api_chat"),
    path("api/stat/", views.api_stat, name="api_stat"),
    path("favicon.ico", views.favicon),
    path("robots.txt", views.robots_txt),
    path("sitemap.xml", sitemap, {"sitemaps": {"home": views.HomeSitemap}}, name="sitemap"),
]
# O'zbekcha: /   Ruscha: /ru/   Inglizcha: /en/
urlpatterns += i18n_patterns(path("", include("core.urls")), prefix_default_language=False)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]

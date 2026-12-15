from debug_toolbar.toolbar import debug_toolbar_urls
from decouple import config
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path(f"{config('PROJECT_URL', default='admin')}/", admin.site.urls),
    path(f"{config('DASHBOARD_URL', default='dashboard')}/", include("dashboard.urls")),
    path("", include("blog.urls")),
]


if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += debug_toolbar_urls()

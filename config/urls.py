from .media import media_file
from django.contrib import admin
from django.urls import include, path
from django.contrib.sitemaps.views import sitemap
from .seo import maps, robots
from .guide import guide
from hesaplar.views import teams
from ilanlar import views
from forum import views as forum
from hesaplar.views import profile, apply_badge, seller
from config.pages import page
from moderasyon.views import report

urlpatterns = [
    path("media/<path:name>", media_file, name="media_file"),
    path("bilgi/<slug:key>/", page, name="page"),
    path("admin/", admin.site.urls),
    path("uyelik/", include("allauth.urls")),
    path("hesabim/rozet/", apply_badge, name="badge"),
    path("satici/<int:pk>/", seller, name="seller"),
    path("hesabim/", profile, name="profile"),
    path("", views.home, name="home"),
    path("ilanlar/", views.index, name="index"),
    path("ilan/ver/", views.edit, name="create"),
    path("ilan/<int:pk>/", views.detail, name="detail"),
    path("ilan/<int:pk>/duzenle/", views.edit, name="edit"),
    path("ilan/<int:pk>/satildi/", views.sold, name="sold"),
    path("forum/", forum.topics, name="forum"),
    path("forum/yeni/", forum.create, name="new"),
    path("forum/<int:pk>/", forum.thread, name="thread"),
    path("yanit/<int:pk>/", forum.vote, name="vote"),
    path("bildir/<str:kind>/<int:pk>/", report, name="report"),
    path("rehber/", guide, name="guide"),
    path("rehber/takimlar/", teams, name="teams"),
    path("rehber/<slug:chapter>/", guide, name="chapter"),
    path("robots.txt", robots),
    path("sitemap.xml", sitemap, {"sitemaps":maps}, name="django.contrib.sitemaps.views.sitemap"),
]

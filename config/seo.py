from django.contrib.sitemaps import Sitemap
from django.http import HttpResponse
from django.urls import reverse
from .guide import CHAPTERS
from .pages import PAGES
from ilanlar.models import Ilan
from forum.models import Konu


class Pages(Sitemap):
    def items(self):
        return [reverse("home"),reverse("index"),"/forum/","/rehber/","/rehber/takimlar/"] + [
            reverse("chapter",args=[k]) for k in CHAPTERS if k!="takvim"] + [reverse("page",args=[k]) for k in PAGES]

    def location(self, item):
        return item


class Listings(Sitemap):
    def items(self):
        return Ilan.objects.filter(yayin="Yayında",sahip__is_active=True).order_by("pk")

    def location(self, item):
        return reverse("detail",args=[item.pk])


class Topics(Sitemap):
    def items(self):
        return Konu.objects.filter(gizli=False,yazar__is_active=True).order_by("pk")

    def location(self, item):
        return reverse("thread",args=[item.pk])


maps = {"pages":Pages,"listings":Listings,"topics":Topics}


def robots(request):
    excluded = ["admin","hesabim","uyelik","bildir","ilan/ver","forum/yeni","yanit"]
    lines = ["User-agent: *"] + [f"Disallow: /{part}/" for part in excluded]
    lines.append("Sitemap: " + request.build_absolute_uri("/sitemap.xml"))
    return HttpResponse("\n".join(lines)+"\n",content_type="text/plain; charset=utf-8")

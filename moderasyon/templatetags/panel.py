from django import template
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.urls import reverse
from django.utils import timezone

from forum.models import Konu, Yanit
from hesaplar.models import Basvuru
from ilanlar.models import Ilan
from moderasyon.models import Bildirim

register = template.Library()

GROUPS = {
    "İçerik": [
        ("ilanlar.ilan", "İlanlar", "package"),
        ("forum.konu", "Forum konuları", "messages-square"),
        ("forum.yanit", "Yanıtlar", "message-circle"),
        ("forum.etiket", "Etiketler", "tags"),
    ],
    "Moderasyon": [
        ("moderasyon.bildirim", "Şikâyetler", "flag"),
        ("hesaplar.basvuru", "Rozet başvuruları", "badge-check"),
    ],
    "Topluluk": [
        ("auth.user", "Kullanıcılar", "users"),
        ("hesaplar.profil", "Profiller", "circle-user-round"),
        ("hesaplar.takim", "Takım arşivi", "graduation-cap"),
    ],
    "Sistem": [
        ("auth.group", "Yetki grupları", "key-round"),
        ("account.emailaddress", "E-posta adresleri", "mail"),
        ("hesaplar.rizakaydi", "Rıza kayıtları", "file-check"),
        ("kayitlar.islemlogu", "İşlem kayıtları", "activity"),
    ],
}


@register.simple_tag
def panel_menu(apps):
    # Only show links Django has already authorized for this staff member.
    links = {entry["model"]._meta.label_lower: entry["admin_url"]
             for app in apps for entry in app["models"] if entry.get("admin_url")}
    groups = []
    for heading, entries in GROUPS.items():
        items = [(links.pop(key), label, icon) for key, label, icon in entries if key in links]
        if items:
            groups.append((heading, items))
    if links:
        groups.append(("Diğer", [(url, key, "boxes") for key, url in links.items()]))
    return groups


@register.simple_tag(takes_context=True)
def overview(context):
    available = {entry["model"]: entry["admin_url"] for app in context["available_apps"]
                 for entry in app["models"] if entry.get("admin_url")}
    cards, queue = [], []
    data = {"cards":cards, "queue":queue, "today":timezone.localdate()}

    def card(model, label, icon, color, count, query=""):
        cards.append((available[model]+query, label, icon, color, count))

    if Ilan in available:
        stats = Ilan.objects.aggregate(
            live=Count("pk",filter=Q(yayin="Yayında",sahip__is_active=True)),
            pending=Count("pk",filter=Q(yayin="Beklemede")),
        )
        card(Ilan,"Yayındaki ilanlar","package","red",stats["live"],"?yayin__exact=Yayında&sahip__is_active__exact=1")
        queue.append((available[Ilan]+"?yayin__exact=Beklemede","İlan onayları","clipboard-check",stats["pending"]))
        data["listings_url"] = available[Ilan]
        data["listings"] = Ilan.objects.select_related("sahip__profil").prefetch_related("gorseller").order_by("-tarih")[:6]
    if User in available:
        card(User,"Kullanıcılar","users","blue",User.objects.count())
    if Konu in available:
        card(Konu,"Forum konuları","messages-square","violet",Konu.objects.count())
        data["topics_url"] = available[Konu]
        data["topics"] = Konu.objects.order_by("-tarih")[:3]
    if Yanit in available:
        card(Yanit,"Forum yanıtları","message-circle","green",Yanit.objects.count())
    if Bildirim in available:
        queue.append((available[Bildirim]+"?incelendi__exact=0","Açık şikâyetler","flag",
                      Bildirim.objects.filter(incelendi=False).count()))
    if Basvuru in available:
        queue.append((available[Basvuru]+"?durum__exact=Beklemede","Rozet başvuruları","badge-check",
                      Basvuru.objects.filter(durum="Beklemede").count()))
    data["pending"] = sum(row[-1] for row in queue)
    return data

from django.contrib import admin
from django.utils.html import format_html, format_html_join
from django.utils.formats import number_format
from .models import Ilan, IlanGorsel


class Gallery(admin.TabularInline):
    model = IlanGorsel
    extra = 0
    max_num = 5


@admin.register(Ilan)
class Listings(admin.ModelAdmin):
    list_display = ["urun","fiyat_etiketi","satici","durum_etiketi","tarih"]
    list_filter = ["yayin","kategori","sahip__is_active"]
    ordering = ["-tarih"]
    list_per_page = 25
    search_fields = ["baslik","sahip__email","sehir"]
    readonly_fields = ["inceleme","galeri","tarih"]
    fieldsets = (
        ("Yayın ve inceleme",{"fields":["galeri","inceleme","yayin","gerekce"]}),
        ("İlan bilgileri",{"fields":["baslik","sahip","tarih","kategori","alt","durum","sehir","fiyat","aciklama"]}),
        ("Teknik bilgiler",{"fields":["marka","teknik","hasar"]}),
    )
    inlines = [Gallery]
    actions = ["approve","remove","reject"]

    def save_model(self, request, obj, form, change):
        if change and form.initial.get("yayin") == "Beklemede":
            if "_approve" in request.POST:
                obj.yayin = "Yayında"
            elif "_reject" in request.POST:
                obj.yayin = "Reddedildi"
        super().save_model(request, obj, form, change)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("sahip__profil").prefetch_related("gorseller")

    @admin.display(description="Fotoğraflar")
    def galeri(self, obj):
        if not obj or not obj.pk or not obj.images:
            return "Fotoğraf yok"
        return format_html_join(" ", '<a href="{}" target="_blank" rel="noopener"><img class="panel-photo" src="{}" alt="İlan fotoğrafı"></a>',
                                ((url,url) for url in obj.images))

    @admin.display(description="İlan", ordering="baslik")
    def urun(self, obj):
        cover = format_html('<img src="{}" alt="">',obj.images[0]) if obj.images else "—"
        return format_html('<span class="product"><span class="cover">{}</span><span>{}<small>{} · {}</small></span></span>',
                           cover,obj.baslik,obj.kategori,obj.sehir)

    @admin.display(description="Fiyat", ordering="fiyat")
    def fiyat_etiketi(self, obj):
        return "Anlaşmalı" if obj.fiyat is None else number_format(obj.fiyat, force_grouping=True) + " ₺"

    @admin.display(description="Satıcı", ordering="sahip__profil__ad")
    def satici(self, obj):
        return getattr(obj.sahip,"profil",None) or obj.sahip.username

    @admin.display(description="Yayın", ordering="yayin")
    def durum_etiketi(self, obj):
        return format_html('<span class="state" data-status="{}">{}</span>', obj.yayin, obj.yayin)

    @admin.action(description="Bekleyen ilanları yayınla",permissions=["change"])
    def approve(self, request, queryset):
        queryset.filter(yayin="Beklemede").update(yayin="Yayında")

    @admin.action(description="Bekleyen ilanları reddet", permissions=["change"])
    def reject(self, request, queryset):
        queryset.filter(yayin="Beklemede").update(yayin="Reddedildi")

    @admin.action(description="Yayından kaldır",permissions=["change"])
    def remove(self, request, queryset):
        queryset.update(yayin="Kaldırıldı")

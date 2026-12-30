from django.contrib import admin
from django.db import transaction
from django.urls import reverse
from django.utils.html import format_html
from forum.models import Konu, Yanit
from ilanlar.models import Ilan
from .models import Bildirim

admin.site.site_header = "Formuladan • Yönetim"
admin.site.index_title = "Genel bakış"
admin.site.enable_nav_sidebar = False
TARGETS = {"ilan":Ilan,"konu":Konu,"yanit":Yanit}


def target(report):
    kind, _, key = report.hedef.partition(" #")
    if kind in TARGETS and key.isdecimal():
        return TARGETS[kind].objects.filter(pk=key).first()


@admin.register(Bildirim)
class Reports(admin.ModelAdmin):
    list_display = ["hedef","icerik","bildiren","tarih","incelendi","sonuc"]
    ordering = ["incelendi","-tarih"]
    list_filter = ["incelendi","sonuc"]
    search_fields = ["hedef","neden"]
    readonly_fields = ["icerik","bildiren","hedef","neden","tarih","sonuc","incelendi"]
    actions = ["dismiss","remove"]
    list_select_related = ["bildiren"]

    def response_change(self, request, obj):
        selected = self.get_queryset(request).filter(pk=obj.pk)
        if "_dismiss" in request.POST:
            self.dismiss(request, selected)
        elif "_remove" in request.POST:
            self.remove(request, selected)
        return super().response_change(request, obj)

    def has_add_permission(self,request):
        return False

    @admin.display(description="İçeriğe git")
    def icerik(self,obj):
        item = target(obj)
        if not item:
            return "İçerik bulunamadı"
        url = reverse(f"admin:{item._meta.app_label}_{item._meta.model_name}_change", args=[item.pk])
        return format_html('<a href="{}">İncele ↗</a>',url)

    @admin.action(description="İncelendi, ihlal bulunmadı", permissions=["change"])
    def dismiss(self,request,queryset):
        queryset.filter(incelendi=False).update(incelendi=True,sonuc="İhlal yok")

    @admin.action(description="İçeriği yayından kaldır ve bildirimi kapat", permissions=["change"])
    @transaction.atomic
    def remove(self,request,queryset):
        for report in queryset.select_for_update().filter(incelendi=False):
            obj = target(report)
            if not obj or not request.user.has_perm(f"{obj._meta.app_label}.change_{obj._meta.model_name}"):
                self.message_user(request,"İçerik bulunamadı veya yetki yetersiz.",level="WARNING")
                continue
            if isinstance(obj,Ilan):
                obj.yayin = "Kaldırıldı"
                obj.save(update_fields=["yayin"])
            else:
                obj.gizli = True
                obj.save(update_fields=["gizli"])
            self.log_change(request,obj,"Bildirim üzerine yayından kaldırıldı")
            queryset.model.objects.filter(hedef=report.hedef,incelendi=False).update(
                incelendi=True,sonuc="Kaldırıldı")

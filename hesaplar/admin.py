from django.contrib import admin
from django.db import transaction
from .models import Profil, Basvuru, Takim


@admin.register(Takim)
class Teams(admin.ModelAdmin):
    list_display = ["sezon","eski","universite","guncel"]
    search_fields = ["eski","universite","guncel"]
    list_filter = ["sezon"]
    list_editable = ["guncel"]


@admin.register(Profil)
class Profiles(admin.ModelAdmin):
    list_display = ["ad","user","rozet","sehir"]
    list_filter = ["rozet","sehir"]
    search_fields = ["ad","user__email"]
    readonly_fields = ["telefon","paylas"]


@admin.register(Basvuru)
class Applications(admin.ModelAdmin):
    list_display = ["ad","tur","user","tarih","durum"]
    list_filter = ["tur","durum"]
    search_fields = ["ad","user__email"]
    readonly_fields = ["ad","tur","user","kaynak","tarih","vergi","durum","hesap_epostasi"]
    actions = ["approve","reject"]
    ordering = ["-tarih"]
    list_select_related = ["user"]

    def has_add_permission(self,request):
        return False

    @admin.display(description="Hesap e-postası")
    def hesap_epostasi(self,obj):
        return obj.user.email

    def response_change(self, request, obj):
        if obj.durum == "Beklemede":
            selected = self.get_queryset(request).filter(pk=obj.pk)
            if "_approve" in request.POST:
                self.approve(request, selected)
            elif "_reject" in request.POST:
                self.reject(request, selected)
        return super().response_change(request, obj)

    @admin.action(description="Kurum bilgilerini kontrol ettim, rozeti ver",permissions=["change"])
    @transaction.atomic
    def approve(self,request,queryset):
        if not request.user.has_perm("hesaplar.change_profil"):
            self.message_user(request,"Profil değiştirme yetkisi gerekli.",level="ERROR")
            return
        for obj in queryset.select_for_update().filter(durum="Beklemede"):
            Profil.objects.update_or_create(user=obj.user,defaults={"rozet":obj.tur,"ad":obj.ad})
            obj.durum = "Onaylandı"
            obj.save(update_fields=["durum"])
            self.log_change(request,obj,"Rozet verildi")

    @admin.action(description="Başvuruyu reddet", permissions=["change"])
    def reject(self,request,queryset):
        queryset.filter(durum="Beklemede").update(durum="Reddedildi")

from django.contrib import admin
from .models import IslemLogu
from hesaplar.models import RizaKaydi


class ReadOnly(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(IslemLogu)
class Events(ReadOnly):
    list_display = ["tarih", "islem", "kullanici", "hedef", "ip"]
    list_filter = ["islem"]


@admin.register(RizaKaydi)
class Consents(ReadOnly):
    list_display = ["tarih", "user", "tur", "paylas", "surum", "ip"]

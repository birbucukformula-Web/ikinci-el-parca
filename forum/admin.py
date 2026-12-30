from django.contrib import admin
from .models import Konu, Yanit, Etiket


class ForumAdmin(admin.ModelAdmin):
    list_filter = ["gizli","tarih"]
    actions = ["hide","show"]

    @admin.action(description="Gizle",permissions=["change"])
    def hide(self,request,queryset):
        queryset.update(gizli=True)

    @admin.action(description="Yeniden göster",permissions=["change"])
    def show(self,request,queryset):
        queryset.update(gizli=False)


@admin.register(Konu)
class Threads(ForumAdmin):
    list_display = ["baslik","kategori","yazar","tarih","gizli"]
    search_fields = ["baslik","metin"]
    exclude = ["cozum"]


@admin.register(Yanit)
class Replies(ForumAdmin):
    list_display = ["konu","yazar","tarih","gizli"]
    search_fields = ["metin"]
    exclude = ["oy"]


admin.site.register(Etiket)

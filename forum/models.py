from django.db import models
from django.contrib.auth.models import User

SECTIONS = ["EV / Elektronik", "IC / Motor", "Şasi & Mekanik", "Aerodinamik",
            "Sponsorluk & Takım Yönetimi", "Yarışma & Lojistik", "Genel"]


class Etiket(models.Model):
    class Meta:
        verbose_name = "Etiket"
        verbose_name_plural = "Etiketler"

    ad = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.ad


class Konu(models.Model):
    class Meta:
        verbose_name = "Konu"
        verbose_name_plural = "Forum konuları"

    etiketler = models.ManyToManyField(Etiket, blank=True)
    yazar = models.ForeignKey(User, on_delete=models.CASCADE)
    kategori = models.CharField(max_length=50, choices=[(s,s) for s in SECTIONS])
    baslik = models.CharField("Başlık", max_length=120)
    gorsel = models.ImageField("Görsel", upload_to="forum/%Y/%m/", blank=True)
    gizli = models.BooleanField("Yayından kaldır", default=False)
    metin = models.TextField("İçerik", max_length=5000)
    tarih = models.DateTimeField(auto_now_add=True)
    cozum = models.ForeignKey("Yanit", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")

    def __str__(self):
        return self.baslik


class Yanit(models.Model):
    class Meta:
        verbose_name = "Yanıt"
        verbose_name_plural = "Yanıtlar"

    konu = models.ForeignKey(Konu, related_name="yanitlar", on_delete=models.CASCADE)
    yazar = models.ForeignKey(User, on_delete=models.CASCADE)
    gorsel = models.ImageField("Görsel", upload_to="forum/%Y/%m/", blank=True)
    gizli = models.BooleanField("Yayından kaldır", default=False)
    metin = models.TextField("Yanıtınız", max_length=5000)
    oy = models.ManyToManyField(User, related_name="oylar", blank=True)
    tarih = models.DateTimeField(auto_now_add=True)

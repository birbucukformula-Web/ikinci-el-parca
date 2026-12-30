from django.contrib.auth.models import User
from django.db import models
from django.dispatch import receiver
from allauth.account.signals import email_confirmed

BADGES = ["FS Takımı", "Öğrenci", "İşletme"]


class Profil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    ad = models.CharField("Görünen ad", max_length=64)
    sehir = models.CharField("Şehir", max_length=40, blank=True)
    bio = models.CharField("Hakkımda", max_length=260, blank=True)
    rozet = models.CharField("Rozet", max_length=30, blank=True, choices=[(b,b) for b in BADGES])
    telefon = models.CharField("Telefon (5XXXXXXXXX)", max_length=10, blank=True)
    paylas = models.BooleanField("Telefonumu ilanlarımda giriş yapan üyelerle paylaşmayı kabul ediyorum.", default=False)

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profiller"

        constraints = [models.UniqueConstraint(fields=["telefon"], condition=~models.Q(telefon=""),
                                               name="unique_nonempty_phone")]

    def __str__(self):
        return self.ad


class Takim(models.Model):
    sezon = models.PositiveSmallIntegerField(default=2026)
    universite = models.CharField("Üniversite",max_length=150)
    eski = models.CharField("Sezondaki adı",max_length=100)
    guncel = models.CharField("Bildirilen yeni ad",max_length=100,blank=True)

    class Meta:
        verbose_name = "Takım kaydı"
        verbose_name_plural = "Takım arşivi"
        ordering = ["-sezon","pk"]
        constraints = [models.UniqueConstraint(fields=["sezon","eski","universite"], name="team_season")]

    def __str__(self):
        return self.guncel or self.eski


class Basvuru(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tur = models.CharField("Rozet", choices=[(b,b) for b in ("FS Takımı","İşletme")], max_length=20)
    ad = models.CharField("Takım adı veya ticari unvan", max_length=64)
    kaynak = models.URLField("Kurumun resmî web sayfası")
    vergi = models.CharField("İşletme vergi numarası", max_length=10, blank=True)
    tarih = models.DateTimeField(auto_now_add=True)
    durum = models.CharField(max_length=20, default="Beklemede", choices=[
        (s,s) for s in ("Beklemede","Onaylandı","Reddedildi")])
    notlar = models.CharField("Başvurana mesaj", max_length=300, blank=True)

    class Meta:
        verbose_name = "Rozet başvurusu"
        verbose_name_plural = "Rozet başvuruları"
        constraints = [models.UniqueConstraint(fields=["user"], condition=models.Q(durum="Beklemede"),
                                               name="one_pending_badge")]


class RizaKaydi(models.Model):
    class Meta:
        verbose_name = "Rıza kaydı"
        verbose_name_plural = "Rıza kayıtları"

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    tur = models.CharField("Tür", max_length=40, default="telefon_paylasimi")
    paylas = models.BooleanField(verbose_name="Onay / beyan")
    tarih = models.DateTimeField(auto_now_add=True)
    ip = models.GenericIPAddressField(null=True)
    surum = models.CharField("Metin sürümü", max_length=20, default="demo-1")


@receiver(email_confirmed)
def student(sender, email_address, **kwargs):
    if email_address.email.lower().endswith(".edu.tr"):
        Profil.objects.filter(user=email_address.user, rozet="").update(rozet="Öğrenci")


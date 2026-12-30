from django.contrib.auth.models import User
from django.db import models


class Sayac(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    eylem = models.CharField(max_length=30)
    baslangic = models.DateTimeField()
    adet = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user","eylem"], name="user_action_limit")]


class Bildirim(models.Model):
    class Meta:
        verbose_name = "Şikâyet"
        verbose_name_plural = "Şikâyetler"

    sonuc = models.CharField("İşlem", max_length=60, blank=True)
    bildiren = models.ForeignKey(User, on_delete=models.CASCADE)
    hedef = models.CharField(max_length=80)
    neden = models.TextField(max_length=1000)
    tarih = models.DateTimeField(auto_now_add=True)
    incelendi = models.BooleanField("İncelendi", default=False)

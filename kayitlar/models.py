import hashlib
import json
from datetime import timezone as tz

from django.contrib.auth.signals import user_logged_in
from django.db import connection, models, transaction
from django.dispatch import receiver
from django.utils import timezone


class IslemLogu(models.Model):
    class Meta:
        verbose_name = "İşlem kaydı"
        verbose_name_plural = "İşlem kayıtları"

    kullanici = models.PositiveBigIntegerField("Kullanıcı no")
    islem = models.CharField("İşlem", max_length=32)
    hedef = models.PositiveBigIntegerField(null=True)
    ip = models.GenericIPAddressField(null=True)
    tarayici = models.CharField(max_length=255)
    tarih = models.DateTimeField(default=timezone.now)
    ozet = models.CharField("Özet", max_length=64)

    def digest(self, previous):
        fields = [previous, self.kullanici, self.islem, self.hedef, self.ip, self.tarayici,
                  self.tarih.astimezone(tz.utc).isoformat()]
        return hashlib.sha256(json.dumps(fields).encode()).hexdigest()


@transaction.atomic
def record(request, user, event, target=None):
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(5182026)")
    last = IslemLogu.objects.order_by("-pk").first()
    entry = IslemLogu(kullanici=user.pk, islem=event, hedef=target,
                      ip=request.META.get("REMOTE_ADDR"),
                      tarayici=request.META.get("HTTP_USER_AGENT","")[:255])
    entry.ozet = entry.digest(last.ozet if last else "")
    entry.save(force_insert=True)


@receiver(user_logged_in)
def login_event(sender, request, user, **kwargs):
    if request:
        record(request, user, "giris")

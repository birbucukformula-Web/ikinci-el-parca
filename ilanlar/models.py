from django.db import models
from django.contrib.auth.models import User

CATEGORIES = [
    ("Motor & Aktarma", "cog"), ("Elektronik & EV", "zap"),
    ("Şasi & Süspansiyon", "car"), ("Fren Sistemleri", "disc-3"),
    ("Jant & Lastik", "circle-dot"), ("Aerodinamik", "wind"),
    ("Pilot Ekipmanları", "shield"), ("Alet & Atölye", "wrench"),
]
CONDITIONS = ["İkinci El", "Sıfır", "Takas", "Ödünç"]


SUBCATEGORIES = {
    "Motor & Aktarma": ["Motor", "Şanzıman", "Diferansiyel", "Aks", "Egzoz", "Soğutma"],
    "Elektronik & EV": ["ECU", "Sensör", "Batarya", "İnvertör", "Kablo ve konnektör", "Gösterge"],
    "Şasi & Süspansiyon": ["Şasi", "Amortisör", "Salıncak", "Direksiyon", "Rulman"],
    "Fren Sistemleri": ["Disk", "Kaliper", "Balata", "Hidrolik"],
    "Jant & Lastik": ["Jant", "Lastik", "Bijon"],
    "Aerodinamik": ["Ön kanat", "Arka kanat", "Difüzör", "Kompozit"],
    "Pilot Ekipmanları": ["Kask", "Tulum", "Eldiven", "Ayakkabı", "Boyun koruması"],
    "Alet & Atölye": ["Kriko", "El aleti", "Ölçüm cihazı", "Tezgâh"],
}


class Ilan(models.Model):
    class Meta:
        verbose_name = "İlan"
        verbose_name_plural = "İlanlar"

    alt = models.CharField("Alt kategori", max_length=48, blank=True)
    hasar = models.CharField("Darbe ve kaza geçmişi", max_length=300, blank=True)
    inceleme = models.CharField("İnceleme nedeni", max_length=240, blank=True, editable=False)
    gerekce = models.CharField("Satıcıya açıklama", max_length=300, blank=True)
    sahip = models.ForeignKey(User, on_delete=models.CASCADE)
    baslik = models.CharField("Başlık", max_length=95)
    kategori = models.CharField(max_length=40, choices=[(c,c) for c,_ in CATEGORIES])
    durum = models.CharField(max_length=15, choices=[(c,c) for c in CONDITIONS])
    sehir = models.CharField("Şehir", max_length=40)
    fiyat = models.PositiveIntegerField("Fiyat (₺, anlaşmalıysa boş bırakın)", blank=True, null=True)
    marka = models.CharField("Marka / Model", max_length=100, blank=True)
    teknik = models.CharField("Ölçüler ve FS kural notu", max_length=240, blank=True)
    aciklama = models.TextField("Açıklama", max_length=5000)
    yayin = models.CharField("Yayın durumu", max_length=20, default="Beklemede",
        choices=[(s,s) for s in ("Beklemede","Yayında","Satıldı","Reddedildi","Kaldırıldı")])
    tarih = models.DateTimeField(auto_now_add=True)
    demo = models.PositiveSmallIntegerField(null=True, editable=False)

    def __str__(self):
        return self.baslik

    @property
    def images(self):
        return [g.dosya.url for g in self.gorseller.all()] or (
            [f"/static/{self.demo}.webp"] if self.demo is not None else [])


class IlanGorsel(models.Model):
    class Meta:
        verbose_name = "İlan fotoğrafı"
        verbose_name_plural = "İlan fotoğrafları"

    ilan = models.ForeignKey(Ilan, related_name="gorseller", on_delete=models.CASCADE)
    dosya = models.ImageField(upload_to="ilan/%Y/%m/")

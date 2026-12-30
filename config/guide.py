from django.http import Http404
from django.shortcuts import render

CHAPTERS = {
    "takvim": "FST ’27 takvimi",
    "nedir": "Formula Student nedir?",
    "etaplar": "Etaplar ve puanlar",
    "muayene": "Teknik muayene",
    "kurallar": "Kural kitabı",
}

# FST Event Handbook 2027 v1.0, TR 4.2 ve Ek A. Saatler Europe/Istanbul.
DATES = [
    ("29 Oca", "19.00", "Kayıt sınavı", "FST"),
    ("30 Oca", "13.00", "Sınav sonuçları", "FST"),
    ("30 Oca", "23.59", "Sonuçlara itiraz için son saat", "FST"),
    ("31 Oca", "15.00", "Yalnızca tekrar kararı alınırsa yeni sınav", "FST"),
    ("14 Şub", "23.59", "Katılım bedeli için son tarih", "Kanal açıklanacak"),
    ("12 Mar", "15.00", "SES, SESA, SE3D, IAD ve ASES", "FSG"),
    ("26 Mar", "15.00", "Elektrik sistemi formu (ESF)", "FSG"),
    ("31 Mar", "23.59", "Bekleme listesi kapanışı", "FST"),
    ("15 Nis", "15.00", "Hibrit sistem formu (HSF)", "FST"),
    ("28 May", "15.00", "BPEFS, BPPV ve TVSD", "FST"),
    ("18 Haz", "15.00", "Elektrik güvenliği sorumlusu yeterliliği (ESOQ)", "FST"),
    ("31 Tem", "23.59", "Davet mektubu talebi", "info@fsturkiye.com"),
    ("15 Ağu", "15.00", "Takım listesi (TMD) ve sürücü kaydı", "FST"),
    ("28 Ağu", "15.00", "Maliyet raporu belgeleri (CRD)", "FST"),
    ("30 Ağu", "15.00", "Araç durum videosu (VSV) ve yakıt siparişi", "FST"),
]
SCORES = [("İş planı sunumu",75),("Maliyet ve imalat",100),("Mühendislik tasarımı",150),
          ("Skidpad",75),("Hızlanma",75),("Autocross",100),("Dayanıklılık",325),("Verimlilik",100)]


def guide(request, chapter="takvim"):
    if chapter not in CHAPTERS:
        raise Http404
    return render(request,"guide.html",{"chapter":chapter,"title":CHAPTERS[chapter],
        "chapters":CHAPTERS,"dates":DATES,"scores":SCORES,
        "pdf":"https://www.fsturkiye.com/_files/ugd/bac820_1cd5d21268ed45b898bb317090ce250d.pdf"})

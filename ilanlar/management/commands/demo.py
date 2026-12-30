from datetime import timedelta
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.utils import timezone
from hesaplar.models import Profil, BADGES
from ilanlar.models import CATEGORIES, CONDITIONS, Ilan
from forum.models import Konu, SECTIONS


class Command(BaseCommand):
    help = "Yerel örnek ilan ve konuları ekler"

    def handle(self, **options):
        if not settings.DEBUG:
            raise CommandError("Sadece geliştirme ortamında çalışır.")
        users = []
        for i, (ad, badge) in enumerate([
            ("Poyraz Racing",0), ("Emre Kaya",1), ("Apex Motorsport",2),
            ("Anka Formula",0), ("Ege Yıldız",1), ("Marmara Racing",0)
        ]):
            user, created = User.objects.get_or_create(username=f"demo_{i}",email=f"demo{i}@example.invalid")
            if created:
                user.set_unusable_password()
                user.save()
            Profil.objects.get_or_create(user=user, defaults={"ad":ad,"rozet":BADGES[badge]})
            users.append(user)
        rows = [
            ("Hoosier R25B Slick Lastik Seti",4,0,12500,"İstanbul","Hoosier R25B","18 × 7.5 – 10","Dört adet kuru zemin lastiği. Geçen sezon yalnızca test günlerinde kullanıldı."),
            ("Karbon Fiber FS Direksiyon",2,1,8750,"Ankara","CF-01","280 mm","Karbon gövde, altı buton ve iki döner anahtar. Hızlı sökme aparatı dahil değil."),
            ("Öhlins TTX25 Amortisör",2,0,24000,"İzmir","Öhlins TTX25","Çift","Yaylar ve rezervuarlarla birlikte iki adet amortisör. Bakım kayıtları mevcut."),
            ("Brembo Fren Diski ve Kaliper",3,1,6200,"Bursa","Brembo","220 mm","Proje değişikliği nedeniyle kullanılmadı."),
            ("Honda CBR600RR Motor",0,0,48000,"Eskişehir","Honda CBR600RR","599 cc","Motor bloğu ve emme manifoldu birlikte verilecek."),
            ("MoTeC M400 ECU",1,2,None,"Kocaeli","MoTeC M400","Kablo seti dahil","Veri kaydedici ile takasa açığız."),
            ("OZ Racing Magnezyum Jant",4,0,5200,"İstanbul","OZ Racing","10 inç","Tek jant. Elden teslim edilebilir."),
            ("Alçak Profil Hidrolik Kriko",7,3,None,"Ankara","Pit","1,5 ton","Yarış haftasında takımlara ödünç verilebilir."),
            ("Karbon Fiber Ön Kanat",5,0,15900,"İzmir","FS Aero","1200 mm","Bağlantı parçaları dahil ön kanat paketi."),
        ]
        for i,(title,cat,cond,price,city,brand,spec,desc) in enumerate(rows):
            obj, created = Ilan.objects.get_or_create(sahip=users[i%6],demo=i, defaults={
                "baslik":title,"alt":["Lastik","Direksiyon","Amortisör","Disk","Motor","ECU","Jant","Kriko","Ön kanat"][i],"kategori":CATEGORIES[cat][0],"durum":CONDITIONS[cond],
                "fiyat":price,"sehir":city,"marka":brand,"teknik":spec,"aciklama":desc,"yayin":"Yayında"})
            if created:
                Ilan.objects.filter(pk=obj.pk).update(tarih=timezone.now()-timedelta(hours=18*i))
        for i,(title,body) in enumerate([
            ("CAN veri kaydı için hangi araçları kullanıyorsunuz?","Test günlerinde farklı sensörlerin zaman damgalarını nasıl eşleştiriyorsunuz?"),
            ("Motor test takvimi","Dinamometre ve pist testleri arasında kaç gün ayırıyorsunuz?"),
            ("Süspansiyon geometrisi için ölçüm düzeneği","Atölyede tekrar edilebilir ölçümler için kullandığınız fikstürleri paylaşabilir misiniz?")
        ]):
            Konu.objects.get_or_create(yazar=users[i],baslik=title,defaults={"metin":body,"kategori":SECTIONS[i]})

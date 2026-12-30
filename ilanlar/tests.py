from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from tempfile import TemporaryDirectory
from pathlib import Path
from django.urls import reverse
from hesaplar.models import Profil, RizaKaydi
from forum.models import Konu, Yanit
from moderasyon.models import Bildirim
from .models import Ilan


class MarketTest(TestCase):
    def upload(self):
        return SimpleUploadedFile("ornek.webp", Path("static/1.webp").read_bytes(), content_type="image/webp")

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.enterContext(override_settings(MEDIA_ROOT=directory.name))
        self.owner = User.objects.create_user(username="owner")
        self.buyer = User.objects.create_user(username="buyer")
        self.profile = Profil.objects.create(user=self.owner,ad="Takım",telefon="5550001111")
        self.data = dict(baslik="Slick Lastik", kategori="Jant & Lastik", alt="Lastik", sehir="Ankara",
                         fiyat=1000, durum="Sıfır", aciklama="Test")
        self.item = Ilan.objects.create(sahip=self.owner, **self.data)
        self.url = reverse("detail",args=[self.item.pk])

    def assert_photo_visible(self, url):
        response = self.client.get(url)
        self.addCleanup(response.close)
        self.assertEqual(response.status_code, 200)
        self.assertIn("no-store", response["Cache-Control"])
        self.assertTrue(b"".join(response.streaming_content))

    def test_photo_visibility(self):
        url = self.item.gorseller.create(dosya=self.upload()).dosya.url
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.owner)
        self.assert_photo_visible(url)
        self.client.logout()
        Ilan.objects.update(yayin="Yayında")
        self.assert_photo_visible(url)
        Ilan.objects.update(yayin="Beklemede")
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_hidden_topic_hides_reply_photos(self):
        topic = Konu.objects.create(yazar=self.owner, gorsel=self.upload())
        reply = Yanit.objects.create(konu=topic, yazar=self.buyer, gorsel=self.upload())
        urls = [topic.gorsel.url, reply.gorsel.url]
        for url in urls:
            self.assert_photo_visible(url)
        Konu.objects.update(gizli=True)
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 404)

    def test_moderation(self):
        self.assertEqual(self.client.get(self.url).status_code,404)
        self.client.force_login(self.buyer)
        self.client.post("/ilan/ver/",dict(self.data,photos=self.upload()))
        pending = Ilan.objects.get(sahip=self.buyer)
        self.assertEqual(pending.yayin,"Beklemede")
        self.assertEqual(self.client.post(self.url+"satildi/").status_code,404)
        pending.yayin="Yayında"
        pending.save()
        self.client.post("/ilan/ver/",dict(self.data,baslik="Ön lastik",photos=self.upload()))
        self.assertEqual(Ilan.objects.filter(yayin="Yayında").count(),2)

    def test_phone(self):
        Ilan.objects.update(yayin="Yayında")
        self.client.force_login(self.buyer)
        self.assertNotContains(self.client.get(self.url),self.profile.telefon)
        self.client.force_login(self.owner)
        self.client.post("/hesabim/",{"telefon":self.profile.telefon,"paylas":"on","ad":"Test"})
        self.assertTrue(RizaKaydi.objects.get().paylas)
        self.client.logout()
        self.assertNotContains(self.client.get(self.url),self.profile.telefon)
        self.client.force_login(self.buyer)
        self.assertContains(self.client.get(self.url),self.profile.telefon)

    def test_lists(self):
        Ilan.objects.update(yayin="Yayında")
        self.assertContains(self.client.get("/ilanlar/",{"q":"slick","min":900}),"Slick Lastik")
        self.assertNotContains(self.client.get("/ilanlar/",{"max":999}),"Slick Lastik")
        self.assertNotContains(self.client.get("/ilanlar/",{"son":"1","grup":"Atölye"}),"Slick Lastik")
        self.assertContains(self.client.get("/ilanlar/?son=1"),"Slick Lastik")

    @override_settings(ACCOUNT_EMAIL_VERIFICATION="mandatory")
    def test_signup(self):
        response = self.client.post(reverse("account_signup"),{
            "ad":"Örnek","kosullar":"on","aydinlatma":"on","email":"test@example.org","password1":"localExample42!",
            "password2":"localExample42!"})
        self.assertEqual(response.status_code,302)
        self.assertTrue(Profil.objects.filter(ad="Örnek").exists())
        self.assertEqual(len(mail.outbox),1)
        self.assertNotIn("_auth_user_id",self.client.session)

    def test_forum(self):
        topic=Konu.objects.create(yazar=self.owner,kategori="Genel",baslik="Soru",metin="Test")
        self.client.force_login(self.buyer)
        self.client.post(reverse("thread",args=[topic.pk]),{"metin":"Yanıt"})
        reply=Yanit.objects.get()
        url=reverse("vote",args=[reply.pk])
        self.client.post(url,{"solve":"1"})
        topic.refresh_from_db()
        self.assertIsNone(topic.cozum)
        self.client.force_login(self.owner)
        self.client.post(url,{"solve":"1"})
        topic.refresh_from_db()
        self.assertEqual(topic.cozum,reply)
        self.client.post(url)
        self.assertEqual(reply.oy.count(),1)
        self.client.post(reverse("report",args=["yanit",reply.pk]),{"neden":"Örnek"})
        self.assertEqual(Bildirim.objects.count(),1)

    def test_subcategory_and_first_photo(self):
        self.client.force_login(self.buyer)
        result = self.client.post("/ilan/ver/",dict(self.data,alt="Disk"))
        self.assertContains(result,"Ana kategoriyle")
        self.assertContains(self.client.post("/ilan/ver/",self.data),"en az bir fotoğraf")
        result = self.client.post("/ilan/ver/",dict(self.data,kategori="Pilot Ekipmanları",alt="Kask",durum="İkinci El"))
        self.assertContains(result,"kaza geçmişini açıklayın")
        Ilan.objects.update(yayin="Yayında")
        self.assertContains(self.client.get("/ilanlar/",{"kategori":"Jant & Lastik","alt":"Lastik"}),"Slick Lastik")
        self.assertNotContains(self.client.get("/ilanlar/",{"alt":"Jant"}),"Slick Lastik")

    def test_duplicate_and_edit(self):
        self.client.force_login(self.owner)
        self.item.yayin = "Yayında"
        self.item.save()
        response = self.client.post("/ilan/ver/",dict(self.data,baslik="sLICK   lastik!",photos=self.upload()))
        self.assertContains(response,"zaten kayıtlı")
        self.assertEqual(Ilan.objects.count(),1)
        self.client.post("/ilan/ver/",dict(self.data,aciklama="Başka ürün",photos=self.upload()))
        self.assertIn("Benzer",Ilan.objects.latest("pk").inceleme)
        self.client.post(self.url+"duzenle/",dict(self.data,baslik="Yeni lastik",photos=self.upload()))
        self.item.refresh_from_db()
        self.assertEqual(self.item.yayin,"Beklemede")

    def test_price_review(self):
        self.client.force_login(self.owner)
        Ilan.objects.update(yayin="Yayında")
        for num in range(3):
            Ilan.objects.create(sahip=self.buyer,yayin="Yayında",**dict(self.data,baslik=str(num)))
        self.client.post("/ilan/ver/",dict(self.data,baslik="Ön tekerlek",fiyat=25,photos=self.upload()))
        obj=Ilan.objects.latest("pk")
        self.assertEqual(obj.yayin,"Beklemede")
        self.assertIn("düşük fiyat",obj.inceleme)

    def test_rate_limit_and_reports(self):
        self.client.force_login(self.buyer)
        Ilan.objects.update(yayin="Yayında")
        url=reverse("report",args=["ilan",self.item.pk])
        for _ in range(5):
            self.assertEqual(self.client.post(url,{"neden":"Kontrol"}).status_code,302)
        self.assertEqual(Bildirim.objects.count(),1)
        self.assertEqual(self.client.post(url,{"neden":"Kontrol"}).status_code,429)
        for _ in range(12):
            self.client.post("/ilan/ver/",{"baslik":"Test"})
        self.assertEqual(self.client.post("/ilan/ver/",self.data).status_code,429)
        self.assertEqual(self.client.get("/ilan/ver/").status_code,200)

    def test_badges(self):
        from hesaplar.models import Basvuru
        self.client.force_login(self.owner)
        data={"tur":"İşletme","ad":"Atölye","kaynak":"https://example.org"}
        self.assertContains(self.client.post("/hesabim/rozet/",data),"10 haneli")
        data["vergi"]="1234567890"
        self.client.post("/hesabim/rozet/",data)
        self.client.post("/hesabim/rozet/",data)
        obj=Basvuru.objects.get()
        self.assertEqual(obj.durum,"Beklemede")
        self.assertContains(self.client.get("/hesabim/"),"Beklemede")
        self.assertNotContains(self.client.get(f"/satici/{self.owner.pk}/"),data["vergi"])
        self.buyer.is_superuser=self.buyer.is_staff=True
        self.buyer.save()
        self.client.force_login(self.buyer)
        url=reverse("admin:hesaplar_basvuru_changelist")
        self.client.post(url,{"action":"approve","_selected_action":[obj.pk]})
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.rozet,"İşletme")
        self.client.force_login(self.owner)
        self.client.post("/hesabim/",{"ad":"Yanlış ad"})
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.ad,"Atölye")

    def test_archive(self):
        from hesaplar.models import Takim
        self.assertEqual(Takim.objects.count(),22)
        for q in ["1.5 Adana Formula Student Team","Temren","Cukurova"]:
            page=self.client.get("/rehber/takimlar/",{"q":q})
            self.assertContains(page,"1.5 Adana Temren")
            self.assertEqual(len(page.context["teams"]),1)

    def test_sitemap_and_info(self):
        self.assertContains(self.client.get("/robots.txt"),"/sitemap.xml")
        self.assertNotContains(self.client.get("/sitemap.xml"),self.url)
        Ilan.objects.update(yayin="Yayında")
        self.assertContains(self.client.get("/sitemap.xml"),self.url)
        self.assertContains(self.client.get("/rehber/"),"29 Ocak 2027")
        self.assertContains(self.client.get("/bilgi/kvkk/"),"Rozet başvurusu")

    def test_forum_media(self):
        self.client.force_login(self.owner)
        payload={"kategori":"Genel","baslik":"Motor önerisi","metin":"Deneme","tags":"ECU, #motor, ECU"}
        self.client.post("/forum/yeni/",dict(payload,gorsel=self.upload()))
        topic=Konu.objects.get()
        self.assertEqual(topic.etiketler.count(),2)
        self.assertTrue(topic.gorsel.name.endswith(".jpg"))
        self.assertContains(self.client.get("/forum/?etiket=ecu"),topic.baslik)
        self.assertNotContains(self.client.get("/forum/?etiket=diger"),topic.baslik)
        url=reverse("thread",args=[topic.pk])
        self.client.post(url,dict(metin="Bir görsel",gorsel=self.upload()))
        reply=Yanit.objects.get()
        self.assertContains(self.client.get(url),reply.gorsel.url)
        reply.gizli=True
        reply.save()
        self.assertNotContains(self.client.get(url),reply.gorsel.url)
        topic.gizli=True
        topic.save()
        self.assertEqual(self.client.get(url).status_code,404)
        self.assertNotContains(self.client.get("/sitemap.xml"),url)

    def test_admin_moderation(self):
        self.owner.is_superuser=self.owner.is_staff=True
        self.owner.save()
        self.client.force_login(self.owner)
        topic=Konu.objects.create(yazar=self.buyer,baslik="İçerik",metin="Deneme",kategori="Genel")
        report=Bildirim.objects.create(bildiren=self.owner,hedef=f"konu #{topic.pk}",neden="Deneme")
        url=reverse("admin:moderasyon_bildirim_changelist")
        self.assertEqual(self.client.get(url).status_code,200)
        self.client.post(url,{"action":"remove","_selected_action":[report.pk]})
        topic.refresh_from_db()
        report.refresh_from_db()
        self.assertTrue(topic.gizli and report.incelendi)

    def test_home_visibility_and_stats(self):
        hidden = User.objects.create_user(username="blocked",is_active=False)
        Ilan.objects.create(sahip=hidden, yayin="Yayında", **dict(self.data, baslik="Kapalı hesap"))
        Ilan.objects.create(sahip=self.owner, yayin="Satıldı", **dict(self.data, baslik="Eski ilan"))
        for n in range(7):
            Ilan.objects.create(sahip=self.owner, yayin="Yayında", **dict(self.data, baslik=f"Ürün {n}"))
        Konu.objects.create(yazar=hidden,baslik="Kapalı konu",metin="Test",kategori="Genel")
        Konu.objects.create(yazar=self.owner,baslik="Gizli konu",metin="Test",kategori="Genel",gizli=True)
        row = Konu.objects.create(yazar=self.owner,baslik="Güncel konu",metin="Test",kategori="Genel")
        Yanit.objects.create(yazar=self.buyer,konu=row,metin="Test",gizli=True)
        self.profile.rozet="FS Takımı"
        self.profile.save()
        response = self.client.get(reverse("home"))
        self.assertTemplateUsed(response,"home.html")
        self.assertEqual(len(response.context["latest"]),6)
        self.assertEqual([n for n,label in response.context["stats"]],[7,2,1,1])
        self.assertContains(response,"Güncel konu")
        self.assertContains(response,"0 yanıt")
        for text in ["Gizli konu","Kapalı konu","Eski ilan","Kapalı hesap","Slick Lastik","Ürün 0"]:
            self.assertNotContains(response,text)
        self.assertContains(response,"Ürün 6")

    def test_marketplace_routes(self):
        self.assertEqual(reverse("index"),"/ilanlar/")
        self.assertTemplateUsed(self.client.get("/ilanlar/"),"index.html")
        self.assertTemplateUsed(self.client.get("/?tema=koyu"),"home.html")
        result = self.client.get("/?son=1&durum=Takas&durum=S%C4%B1f%C4%B1r")
        self.assertRedirects(result,"/ilanlar/?son=1&durum=Takas&durum=S%C4%B1f%C4%B1r")
        self.assertContains(self.client.get("/sitemap.xml"),"/ilanlar/")

    def test_home_without_public_content(self):
        result = self.client.get("/")
        self.assertContains(result,"Henüz yayında ilan yok")
        self.assertContains(result,"Henüz konu açılmadı")

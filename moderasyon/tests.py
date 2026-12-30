from django.contrib.auth.models import Permission, User
from django.test import TestCase
from django.urls import reverse

from forum.models import Konu
from hesaplar.models import Basvuru, Profil
from ilanlar.models import Ilan
from .models import Bildirim


class PanelTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("paneladmin", "admin@example.invalid")
        self.owner = User.objects.create_user("demo")
        self.item = Ilan.objects.create(sahip=self.owner,baslik="Deneme lastiği",
            kategori="Jant & Lastik",alt="Lastik",durum="Sıfır",sehir="Adana",aciklama="Deneme")
        self.topic = Konu.objects.create(yazar=self.owner,baslik="Forum örneği",
                                          kategori="Genel",metin="İçerik")
        self.client.force_login(self.admin)

    def test_panel_permissions(self):
        staff = User.objects.create_user("editor",is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="view_ilan"))
        self.client.force_login(staff)
        page = self.client.get(reverse("admin:index"))
        self.assertContains(page,self.item.baslik)
        self.assertNotContains(page,self.topic.baslik)
        self.assertNotContains(page,"Rozet başvuruları")
        self.assertNotContains(page,"Kullanıcılar")
        self.assertNotContains(self.client.get(reverse("admin:ilanlar_ilan_change",
                                                       args=[self.item.pk])), "Onayla ve yayınla")

    def test_dashboard_links(self):
        page = self.client.get(reverse("admin:index"))
        self.assertContains(page,self.topic.baslik)
        for url, *_ in page.context["dash"]["cards"] + page.context["dash"]["queue"]:
            self.assertEqual(self.client.get(url).status_code,200,url)
        self.assertEqual(page.context["dash"]["pending"],1)

    def test_approve_listing(self):
        url = reverse("admin:ilanlar_ilan_change",args=[self.item.pk])
        response = self.client.post(url, {
            "sahip":self.owner.pk,"baslik":self.item.baslik,"kategori":self.item.kategori,
            "alt":"Lastik","durum":"Sıfır","sehir":"Adana","aciklama":"Deneme",
            "yayin":"Beklemede","gorseller-TOTAL_FORMS":"0","gorseller-INITIAL_FORMS":"0",
            "_approve":"1",
        })
        self.assertEqual(response.status_code,302)
        self.item.refresh_from_db()
        self.assertEqual(self.item.yayin,"Yayında")

    def test_review_forms(self):
        app = Basvuru.objects.create(user=self.owner,ad="Takım",tur="FS Takımı",
                                     kaynak="https://example.org")
        self.client.post(reverse("admin:hesaplar_basvuru_change",args=[app.pk]),
                         {"_approve":"1","notlar":"Kontrol edildi"})
        app.refresh_from_db()
        self.assertEqual(app.durum,"Onaylandı")
        self.assertEqual(app.notlar,"Kontrol edildi")
        self.assertEqual(Profil.objects.get(user=self.owner).rozet,"FS Takımı")
        report = Bildirim.objects.create(bildiren=self.owner,hedef=f"konu #{self.topic.pk}",neden="Test")
        self.client.post(reverse("admin:moderasyon_bildirim_change",args=[report.pk]),{"_remove":"1"})
        report.refresh_from_db()
        self.topic.refresh_from_db()
        self.assertTrue(report.incelendi)
        self.assertTrue(self.topic.gizli)

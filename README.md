# Formuladan

Formula Student takımları için ücretsiz parça ilanları ve teknik forum. Yerel geliştirme sürümü.

## Windows / PowerShell

PowerShell'i `manage.py` dosyasının bulunduğu proje klasöründe açın.

### İlk kurulum

Python 3.14 kuruluysa aşağıdaki komutları sırayla çalıştırın. Örnek ilan ve forum konuları istemiyorsanız `demo` satırını atlayın.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py demo
```

### Siteyi başlatma

İlk kurulumdan sonra ve siteyi her yeniden açtığınızda şu komutu çalıştırın.

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

PowerShell penceresini açık tutun ve tarayıcıda [http://127.0.0.1:8000/](http://127.0.0.1:8000/) adresine gidin. Sunucuyu durdurmak için PowerShell'de `Ctrl+C` tuşlarına basın.

[Ana sayfa](http://127.0.0.1:8000/) · [İlanlar](http://127.0.0.1:8000/ilanlar/) · [Son ilanlar](http://127.0.0.1:8000/ilanlar/?son=1) · [Forum](http://127.0.0.1:8000/forum/) · [Yönetim](http://127.0.0.1:8000/admin/)

- Python 3.14 ile test edildi. Arayüz Django şablonları ve yerel CSS kullanır. Node kurulumu gerekmez.
- İsteğe bağlı demo komutu 9 ilan ve 3 konu oluşturur. Örnek kullanıcıların parolaları kullanılamaz. İlanlar ve görseller temsilidir. Kişisel veri girmeden deneyin.
- Kayıt onay bağlantıları geliştirme sunucusunun terminaline yazılır. Sunucu penceresini kendiniz açmak için yukarıdaki son komutu kullanın.
- Yerel yönetici gerektiğinde `.\.venv\Scripts\python.exe manage.py createsuperuser` çalıştırın. Yönetim panelinde bekleyen ilanları seçerek yayınlayabilirsiniz.
- Test için `.\.venv\Scripts\python.exe manage.py test` çalıştırın.
- Yerelde SQLite kullanılır. PostgreSQL için PGDATABASE, PGHOST, PGPORT, PGUSER ve PGPASSWORD değişkenlerini tanımlayıp migrate çalıştırın. SQLite verileri otomatik taşınmaz.
- Yerel yazı tipleri Fontsource, simgeler Lucide üzerinden alındı. Lisanslar static/fonts ile static/icons altında. Araç çizimi ve demo ürün görselleri ImageGen ile üretildi.

## Yerel giriş testi

Normalde e-posta doğrulaması zorunludur. Yalnızca yerel SQLite geliştirme ortamında doğrulamasız kayıt ve giriş denemek için proje kökünde `.env.local-test` dosyasına tek satır olarak `skip-email-verification` yazıp sunucuyu yeniden başlatın. Bu dosya Git'e dahil edilmez. Test sunucusunu yalnızca 127.0.0.1 üzerinde çalıştırın.

Dosyayı kaldırıp sunucuyu yeniden başlattığınızda yeni girişlerde doğrulama tekrar zorunlu olur. Mevcut oturumlar için çıkış yapın. Test modu hiçbir adresi doğrulanmış saymaz, öğrenci rozeti veya yönetici yetkisi vermez. Yönetici kullanıcıları Hesabım sayfasından yönetim paneline geçebilir.

## Beta öncesi

Yayın kararı bekleniyor. GitHub Pages statik sayfa sunar. Django uygulaması için ayrıca Python çalıştırabilen bir ortam gerekir. GitHub'a otomatik gönderim yapılmaz.

Yereldeki doğrulama e-postaları konsola yazılır. Canlı ayar taslağı config/production.py içinde. Gerçek SMTP, PostgreSQL ve yedekleme henüz denenmedi. Canlı ayarlar ortak önbellek için createcachetable gerektirir. Bilgi sayfaları yerelde taslaktır. Canlı ortam için POLICY_DIR altında config/pages.py içindeki her anahtara karşılık gelen onaylı UTF-8 metinler gerekir (örneğin kvkk.txt). POLICY_VERSION ile sürüm belirtilir. Taslaklar hukuk onayı almamıştır.

Kayıt, giriş, ilan ve forum işlemleri için yerel kayıtlar eklendi. manage.py log_kontrol özet sırasını kontrol eder. Bu kontrol tek başına harici yedek veya değiştirilemez kayıt sağlamaz. Üyelik hız sınırları allauth tarafından yönetilir. Sunucu ayarları ve beta kontrolleri için formuladan.md planını takip edin.

## İlanlar ve moderasyon

- Alt kategorileri ilanlar/models.py içindeki SUBCATEGORIES belirler. Yeni ilanda en az bir, en fazla beş fotoğraf gerekir. Tarihli kâğıdı yönetici görselden kontrol eder. Otomatik görüntü doğrulaması yoktur.
- Hesap başına 10 dakikada 12 ilan oluşturma veya düzenleme isteği ve 5 bildirim isteği kabul edilir. Hatalı gönderimler de sayılır. Yönetim panelinden bekleyen ilanları ve inceleme gerekçelerini kontrol edin. Düzenlenen ilanlar yeniden onaya gider.
- Aynı satıcının aktif veya bekleyen ilanlarındaki aynı başlık ve metin engellenir. Yakın eşleşmeler incelemeye yönlendirilir. Diğer satıcıların aynı alt kategoride en az 3 fiyatı varsa en yeni 50 fiyatın medyanının %20’sinden düşük teklifler incelemeye gider.
- Rozet başvurusunda yöneticinin hesap e-postasını, resmî kurum sayfasını ve işletme beyanını kontrol etmesi gerekir. Onaylanan kurum adı profil adı olur. Vergi numarası halka gösterilmez. Hukuki değerlendirme öncesi gerçek başvuru almayın.
- Bildirimler ekranında içeriği inceleyip kaldırabilir veya ihlal yok şeklinde kapatabilirsiniz. Kaldırılan içeriklerin görselleri diskte kalır ancak herkese açık erişim kapanır. Saklama ve silme süreleri canlı öncesinde belirlenmelidir.
- Sunucuda `/media/` isteklerini Django'ya yönlendirin. Bu klasörü doğrudan web sunucusundan sunmayın veya CDN'de önbelleğe almayın. Fotoğraf erişim izinlerini Django her istekte kontrol eder. `/static/` için `collectstatic` kullanın.

## Rehber

- [FST ’27](https://www.fsturkiye.com/27) ve [28 Aralık 2026 tarihli v1.0 kitapçık](https://www.fsturkiye.com/_files/ugd/bac820_1cd5d21268ed45b898bb317090ce250d.pdf) temel alındı. Yeni sürümlerde config/guide.py ve templates/guide.html içeriğini karşılaştırın.
- [Takım arşivi](http://127.0.0.1:8000/rehber/takimlar/) ekibin sağladığı 22 satırlık geçmiş sezon listesidir. Güncel adları yönetimde Takım arşivi bölümünden düzenleyin. Arşiv rozet vermez ve katılım kanıtı sayılmaz.

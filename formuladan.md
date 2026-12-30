# formuladan.com — Proje Planı (Django, 3 Hafta)

> Durum: Taslak v1 · Hazırlayan: ekip · Güncelleme: 24 Aralık 2026
> Arayüz taslağı: [`taslak/formuladan-taslak.html`](taslak/formuladan-taslak.html) (tek dosya, tarayıcıda açılır)

---

## 1. Özet ve alınan kararlar

**Amaç:** Türkiye'deki Formula Student takımları, öğrenciler, atölyeler ve tedarikçiler için parça/alet/ekipman **ilan platformu** ve teknik bilgi paylaşım **forumu**.

**İş modeli:** Ödeme, tahsilat, komisyon, reklam ve bağış **yoktur**. Platform yalnızca iletişim köprüsüdür.

| Konu | Karar |
|---|---|
| İşleten | Üniversite FS takımı (üniversite topluluğu/kulübü adına, danışman hocanın bilgisi ve onayıyla) |
| Teknoloji | **Django** + PostgreSQL (bakımını sen üstleneceğin için ana karar Django; ekip arkadaşı arayüz/şablon tarafında Tailwind + HTMX ile ilerleyebilir, bkz. Bölüm 9) |
| Hosting | **Türkiye'de** (VPS veya Python destekli hosting) |
| Forum | İlk sürümde **var** |
| SMS doğrulama | İlk sürümde **yok** (sahte ilan artarsa 2. aşamada eklenir) |
| Giriş | E-posta + şifre (e-posta doğrulamalı). Google girişi yok, yurt dışı veri aktarımı minimumda kalsın |
| Süre | **3 hafta**, ardından kapalı beta |
| Para | Hiçbir özellik ücretli değil, reklam/öne çıkarma yok |

---

## 2. Kapsam

### İlk sürümde OLACAK
**İlanlar**
- Kategori ağacı (8 ana kategori), şehir, durum (Sıfır / İkinci El / Takas / Ödünç), satıcı rozeti filtreleri
- İlan verme (en fazla 5 fotoğraf, yüklerken küçültme), düzenleme, "Satıldı" işaretleme
- İlan detay: galeri, teknik bilgi tablosu (marka/model, ölçü, FS kural notu), satıcı kutusu
- "Telefonu Göster" ve "WhatsApp" yalnızca **giriş yapmış** kullanıcıya, yalnızca satıcı rızası varsa
- Sabit güvenlik uyarı bandı, "İlanı Bildir" butonu
- Yeni hesabın **ilk ilanı moderatör onayına** düşer

**Forum**
- 7 alt kategori: EV/Elektronik, IC/Motor, Şasi & Mekanik, Aerodinamik, Sponsorluk & Takım Yönetimi, Yarışma & Lojistik, Genel
- Konu açma, yanıt, görsel ekleme, etiket, faydalı cevap oylama, "Çözüm olarak işaretle", her gönderide "Bildir"
- FS Rehberi: 4 statik sayfa (Formula Student Nedir?, Yarışma Etapları, Teknik Muayene İpuçları, Kural Kitabı Özetleri)

**Altyapı / hukuk**
- Rozetler: Öğrenci (`.edu.tr`), Doğrulanmış FS Takımı (admin onayı), İşletme (admin onayı)
- Moderasyon: Django admin (ilan onayı, bildirimler, kaldırma, kullanıcı engelleme)
- Uygulama düzeyinde log: kayıt, giriş, ilan, forum mesajı için IP + zaman damgası
- Hukuki sayfalar: Kullanım Koşulları, KVKK Aydınlatma Metni, Telefon Paylaşım Rızası, Çerez/Gizlilik, İlan Kuralları (yasak ürünler), Forum Kuralları, Hakkımızda, İletişim

### İlk sürümde OLMAYACAK
SMS doğrulama, kullanıcılar arası mesajlaşma, favoriler, ücretli özellikler, mobil uygulama, kimlik/belge yükleme.

---

## 3. Teknik mimari

| Katman | Seçim |
|---|---|
| Backend | Django 5.x |
| Veritabanı | PostgreSQL (hosting'e bağlı olarak MySQL de olabilir) |
| Arayüz | Django şablonları + HTMX (küçük etkileşimler) + Tailwind veya Bootstrap |
| Üyelik | `django-allauth` (e-posta doğrulaması) |
| Görsel | Pillow ile boyutlandırma/sıkıştırma, sunucu diski (`MEDIA_ROOT`), nginx ile servis |
| Moderasyon | Django admin, özelleştirilmiş liste/filtre/aksiyonlar |
| Hız sınırlama | `django-ratelimit` (giriş, ilan verme, bildirim) + basit bot tuzağı alanı |
| Dağıtım | Ubuntu + nginx + gunicorn + PostgreSQL, Let's Encrypt SSL |
| Yedekleme | Günlük `pg_dump` + `media/` kopyası, ayrı bir yere |
| Hata izleme | Başlangıçta log dosyası + e-posta bildirimi (Sentry yurt dışı olduğu için sonra değerlendirilir) |

### Django uygulamaları (apps)
```
formuladan/
├── hesaplar/      kullanıcı profili, rozet, telefon, rıza kayıtları
├── ilanlar/       kategori, ilan, ilan görseli, filtre/arama
├── forum/         kategori, konu, yanıt, oy, etiket, çözüm işareti
├── moderasyon/    bildirim (şikayet), engelleme, admin özelleştirmeleri
├── kayitlar/      IP/zaman logları (yalnızca ekleme, değiştirilemez)
└── sayfalar/      FS Rehberi ve hukuki statik sayfalar
```

### Veri modeli (özet)

| Model | Önemli alanlar |
|---|---|
| `Profil` | kullanıcı, telefon, şehir, rozet (yok/öğrenci/fs_takimi/isletme), üyelik tarihi, `telefon_paylasim_riza` (bool + tarih) |
| `RizaKaydi` | kullanıcı, tür (kvkk_aydinlatma / telefon_paylasim / kullanim_kosullari), metin sürümü, tarih, IP |
| `Kategori` | ad, üst kategori (ağaç), slug |
| `Ilan` | sahip, kategori, başlık, açıklama, marka/model, teknik notlar, fiyat (boş = anlaşmalı), şehir, durum, durum_etiketi (sıfır/ikinci_el/takas/ödünç), yayın durumu (beklemede/yayında/reddedildi/satıldı/kaldırıldı), tarih |
| `IlanGorsel` | ilan, görsel, sıra |
| `ForumKategori`, `Konu` | kategori, yazar, başlık, içerik, etiketler, çözüldü mü, tarih |
| `Yanit` | konu, yazar, içerik, çözüm mü, oy sayısı |
| `Oy` | kullanıcı, yanıt (tekil kısıt) |
| `Bildirim` | bildiren, hedef (ilan/konu/yanıt), neden, açıklama, durum (açık/incelendi/kaldırıldı/reddedildi) |
| `IslemLogu` | kullanıcı, işlem türü, IP, kullanıcı aracısı, zaman, özet değer (zincirleme hash) |

---

## 4. Arayüz taslağı

Orijinal HTML taslağı arşivde bulunmuyor. [Altı ekran görüntüsüne ulaşın](taslak/ekran-goruntuleri/).
Ekran görüntüleri: [`taslak/ekran-goruntuleri/`](taslak/ekran-goruntuleri/)

Taslakta bulunan ekranlar (adres çubuğuna eklenen `#...` ile açılır):

| Ekran | Adres |
|---|---|
| İlanlar ana sayfa (hero, kategori çipleri, filtre paneli, kartlar) | `#ilanlar` |
| İlan detay (galeri, teknik tablo, satıcı kutusu, uyarı bandı, bildir) | `#detay` |
| Forum (kategoriler, FS Rehberi, konu listesi, etiketler) | `#forum` |
| Forum konusu (çözüm işareti, oylama, cevap kutusu, bildir) | `#konu` |
| Açık/koyu tema | `?tema=acik` veya `?tema=koyu` |

**Tasarım dili ve tipografi sistemi** ("AI şablonu" görünümünden uzak, motorsport/mühendislik odaklı):
- **Renkler:** Varsayılan **açık tema** (kırık beyaz `#F4F5F7` zemin, `#FFFFFF` kart, `#0D0F13` siyah metin, `#E10600` yarış kırmızısı). Koyu temada zemin **lacivert-siyah** (`#0B1220`), kart `#111B2E`, vurgu `#E10600`.
- **Fontlar (yerel WOFF2 — Google Fonts çağrısı yok, KVKK uyumlu):**
  - Başlıklar: **Chakra Petch** (600, 700)
  - Gövde metni: **Plus Jakarta Sans** (400, 500, 700)
  - Teknik veriler / telemetri / fiyat / tarih / kod: **JetBrains Mono** (500)
- **Tipografi kuralları:**
  - Ana başlıklar (H1): masaüstünde `56px–68px`, sıkı harf aralığı (`-0.035em`)
  - Bölüm başlıkları (H2): `32px–34px` (`-0.025em`)
  - Gövde metni: `16px–17px`, `line-height: 1.6`, paragraf genişliği en fazla `65ch`
  - Üst etiketler / küçük başlıklar: `12px`, büyük harf (`uppercase`), geniş harf aralığı (`+0.15em`)
  - Emojiler yerine sade tipografi ve çizgisel simgeler; keskin mühendislik köşeleri (`4px–6px`)

> Taslaktaki fotoğraflar örnektir (Wikimedia Commons). Kaynaklar: [`taslak/gorseller/KAYNAKLAR.md`](taslak/gorseller/KAYNAKLAR.md). Font dosyaları: [`taslak/fontlar/`](taslak/fontlar/). Fotoğraflar canlı sitede kullanılmayacak.

### Seçilen ekran görüntüleri (açık tema)

![İlanlar ana sayfa](taslak/ekran-goruntuleri/1-ilanlar-acik.png)

![İlan detay](taslak/ekran-goruntuleri/2-ilan-detay-acik.png)

![Forum](taslak/ekran-goruntuleri/3-forum-acik.png)

![Forum konusu](taslak/ekran-goruntuleri/4-forum-konu-acik.png)

Koyu tema (lacivert) örneği: [`5-ilanlar-koyu-lacivert.png`](taslak/ekran-goruntuleri/5-ilanlar-koyu-lacivert.png), [`6-forum-koyu-lacivert.png`](taslak/ekran-goruntuleri/6-forum-koyu-lacivert.png)

---

## 5. Doğrulama ve dolandırıcılık önlemleri

**Belge yükletme yok.** Kimlik/vergi levhası toplamak KVKK yükü ve kullanıcı kaybı getirir. Yerine kademeli yaklaşım:

| Satıcı | Doğrulama |
|---|---|
| Herkes | E-posta doğrulaması, rıza kutuları |
| Öğrenci | `.edu.tr` e-postası → "Öğrenci" rozeti (otomatik) |
| FS takımı | Takımın resmi hesabı veya hoca e-postası → admin onayıyla "Doğrulanmış FS Takımı" |
| İşletme | Unvan + vergi numarası beyanı, admin kontrolü |

**Ek önlemler:** ilk ilan onayı, "ürün yanımda" fotoğrafı (kâğıtta `formuladan.com` + tarih), yeni hesaba ilk 2 hafta en fazla 3 ilan, telefonun yalnızca girişli kullanıcıya gösterilmesi, şüpheli ilan işaretleme (çok düşük fiyat, tekrar eden metin), aynı e-posta/telefonla yeniden kayıt engeli, "kapora göndermeyin" uyarısı.

**2. aşama (gerekirse):** SMS doğrulama.

---

## 6. Hukuki kontrol listesi

> Bu liste web kaynaklarından derlenmiştir, hukuki tavsiye değildir. "Teyit" işaretli maddeleri yayından önce üniversite hukuk müşavirliğine sorun.

| # | Madde | Durum |
|---|---|---|
| 1 | Danışman hoca ve üniversite topluluk yönetimi onayı alınacak (siteyi takım adına işletme) | ☐ |
| 2 | **BTK yer sağlayıcı bildirimi** (e-Devlet) | ☐ Teyit |
| 3 | **Trafik logu** (IP + zaman) saklama. Kaynaklarda 1–2 yıl, bütünlük korunmalı | ☐ Teyit |
| 4 | Hosting sağlayıcısında Türkiye sunucusu, 5651 log hizmeti, yedekleme | ☐ |
| 5 | **KVKK aydınlatma metni** (açık rıza değildir) | ☐ |
| 6 | **Telefon paylaşım rızası**: ayrı, önceden işaretlenmemiş kutu; tarih/IP ile kayıt | ☐ |
| 7 | VERBİS muafiyeti | ☐ Teyit |
| 8 | Yurt dışı aktarım: Türkiye hosting + yurt dışı servis yok (Google girişi, yurt dışı analitik/CDN vb. eklenmeyecek). Cloudflare kullanılacaksa avukata sorulacak | ☐ Teyit |
| 9 | Her ilan ve forum mesajında **"Bildir"**, bildirimler hızlı incelenip kaldırılacak | ☐ |
| 10 | Sitede işleten/iletişim bilgisi (Hakkımızda/İletişim) | ☐ |
| 11 | ETBİS / 6563 / vergi idaresi bildirimi gerekli mi? | ☐ Teyit |
| 12 | Kullanım koşullarında: platform taraf değildir, ödeme/teslimattan sorumlu değildir, 18 yaş şartı, yasak ürünler, içerik lisansı | ☐ |
| 13 | **Kırmızı çizgiler:** reklam, öne çıkarma ücreti, komisyon, bağış butonu eklenmeyecek | ☐ |
| 14 | İkinci el pilot güvenlik ekipmanı (kask vb.) için "darbe/kaza geçmişi" alanı ve sorumluluk reddi | ☐ |
| 15 | Hukuk müşavirliğine gönderilecek 6 soru (aşağıda) | ☐ |

### Hukuk müşavirliğine sorular
1. Üniversite topluluğu adına işletilen ücretsiz, ödemesiz ilan + forum sitesi için BTK yer sağlayıcı bildirimi gerekli mi? Hangi kategori?
2. Trafik kaydı için güncel saklama süresi nedir? Zaman damgası zorunlu mu, hangi yöntem yeterli?
3. Türkiye'de barındırılan sitede yurt dışı aktarım yükümlülüğü doğar mı? Cloudflare gibi bir CDN kullanımı için ne gerekir?
4. Topluluk olarak VERBİS muafiyeti var mı?
5. Bu site ETBİS / 6563 kapsamında mı? Vergi idaresine bildirim yükümlülüğü doğar mı?
6. Hazırladığımız telefon paylaşım rızası ve kullanım koşulları metinleri yeterli mi? Resmi talep geldiğinde kullanıcı bilgisini nasıl paylaşmalıyız?

---

## 7. 3 haftalık takvim

| Hafta | Kişi 1 — Arayüz / İçerik | Kişi 2 — Backend / Güvenlik |
|---|---|---|
| **0** (hemen) | Taslağı gözden geçir, ekran görüntüsünü seç. Hoca ile görüş. Bandocu görüşmelerini topla | Hosting sağlayıcılarını karşılaştır (Python, TR sunucu, 5651 log, yedek). Hukuk sorularını gönder |
| **1** | Temel şablon (navbar, footer, bant), ilan listesi + detay şablonları, Tailwind/Bootstrap kurulumu | Django proje iskeleti, modeller, kayıt/giriş (e-posta doğrulaması), rıza kayıtları, ilan CRUD, görsel yükleme, log middleware'i |
| **2** | İlan verme formu, filtre paneli, forum liste/konu/yanıt şablonları, "Bildir" modalı | İlan arama + filtre + sayfalama, forum modelleri ve görünümleri (çözüm, oy, etiket), `Bildirim` modeli, admin onay akışı, rozet mantığı |
| **3** | Hukuki sayfa metinleri, FS Rehberi sayfaları, mobil cila, SEO (başlık, meta, sitemap) | Sunucu kurulumu (nginx, gunicorn, SSL), yedekleme, rate limit, log/rıza testleri, güvenlik kontrolü. **Kapalı beta (3–5 takım)** |

**Hafta 1 sonu:** hukuki metin taslakları hukuk müşavirliğine gitsin (cevap süresi uzun olabilir).  
**Hafta 3 sonu:** kapalı beta, ilk 20–30 ilan ve forum konuları doldurulsun, sonra tüm takımlara duyuru.

---

## 8. Kontrol listesi (beta öncesi)

- [ ] Kayıt, giriş, ilan verme, forum mesajı anında IP + zaman logu yazılıyor
- [ ] Telefon yalnızca girişli kullanıcıya ve rıza veren satıcının ilanında görünüyor
- [ ] Rıza kutuları önceden işaretli değil, kayıt altına alınıyor
- [ ] Yeni hesabın ilk ilanı onay bekliyor
- [ ] "Bildir" butonu ilan, konu ve yanıtta var, admin panelinde görünüyor
- [ ] Güvenlik uyarı bandı ilan detayında görünüyor
- [ ] Yedek alınıyor ve geri yükleme denendi
- [ ] SSL, güvenlik başlıkları, `DEBUG=False`, gizli anahtarlar ortam değişkeninde
- [ ] Hukuki sayfalar yayında, hukuk müşavirliği kontrolünden geçti
- [ ] BTK bildirimi yapıldı
- [ ] Mobilde ilan listesi, detay ve forum test edildi

---

## 9. Teknoloji kararı (Django — kesinleşti)

Uzun vadeli bakımı üstleneceğin için **Django + PostgreSQL** ile ilerleme kararı alındı.

| Konu | Django | Next.js / Node |
|---|---|---|
| Moderasyon paneli | Hazır admin (ilk sürümde büyük zaman kazancı) | Sıfırdan yazılır |
| Üyelik / yetki | Hazır, olgun (`django-allauth`) | Auth kütüphanesi + kendi rozet/yetki kodunuz |
| Türkiye hosting | VPS'te sorunsuz | Çalışır ama kendi sunucuda yönetilir (Vercel yok) |
| Sürüm kararlılığı | Uzun destekli (LTS) sürümler, devir kolay | Ekosistem hızlı değişir |

**Ekip uyumu notu:** Next.js bilen ekip arkadaşı ilk sürümde HTML/CSS (Tailwind) ve Django şablonları / HTMX ile arayüzü rahatlıkla kurabilir; React/Next.js gereksinimi olmaz. İleride ayrı bir ön yüz veya mobil uygulama ihtiyacı doğarsa Django'ya REST API (DRF) eklenip Next.js ön yüze geçme yolu her zaman açıktır.

---

## 10. Açık konular

1. Hosting sağlayıcısı kim olacak? (Python destekli VPS mi, paylaşımlı mı?)
2. Tailwind mi, Bootstrap mi?
3. Veritabanı PostgreSQL mi, MySQL mi (hosting'e göre)?
4. Cloudflare kullanılacak mı? (Hukuki olarak avukata danışılmalı)
5. Takım listesi ve kullanıcı görüşmeleri (Bandocu): 15 Aralık teslim tarihi vardı, durum nedir?

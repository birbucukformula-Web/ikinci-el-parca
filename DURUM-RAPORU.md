# Formuladan | 29 Aralık 2026 durum raporu

**Yerel demo hazır. Gerçek kullanıcılarla kapalı beta için yayın hazırlıkları sürüyor.**

## Çalışan özellikler

- İlan oluşturma, düzenleme, satıldı işareti, fotoğraf yükleme, alt kategoriler, arama ve filtreleme
- Üyelik, profil, telefon paylaşım tercihi, takım ve işletme rozeti başvuruları
- Görsel ve etiket içeren forum, yanıtlar, faydalı oyları ve çözüm seçimi
- İlk ilan onayı, tekrar kontrolü, şüpheli ilanların incelenmesi, bildirimler, işlem sınırları ve yönetim paneli
- Açık ve koyu tema, mobil görünüm, site haritası ve robots.txt
- FST 2027 rehberi ve 22 geçmiş sezon takım kaydı. 1.5 Adana Temren eski adıyla da bulunabiliyor. Arşiv 2027 katılımını göstermiyor.

## Ekip kararları

1. Ana sayfa motor sporları parça pazarına odaklanıyor. İlanlar ayrı sayfada.
2. FS Rehberi ana menüden çıkarıldı. Takım arşivi ve rehber bağlantıları korunuyor.
3. Alan adı, hosting, ekip e-postası, yönetici ve moderasyon sorumluları kim tarafından yönetilecek?

## Kapalı beta öncesi

| İş | Tamamlanma ölçütü |
|---|---|
| Test ortamı | PostgreSQL, HTTPS, statik dosyalar ve medya çalışmalı. Kaldırılan içeriğin fotoğrafları eski bağlantıdan erişilebilir kalmamalı. |
| E-posta | Takım adresinden gönderilen doğrulama ve parola sıfırlama bağlantıları gerçek bir test kutusunda açılmalı. |
| İşletim | Veritabanı ve görsel yedekleri ayrı bir test ortamında geri yüklenmeli. Hata takibi ve işlem kaydı saklama düzeni denenmeli. |
| Ekip ve hukuk | İşleten ve iletişim bilgileri kesinleşmeli. Metinler, saklama süreleri ve BTK dahil olası bildirim yükümlülükleri üniversiteyle değerlendirilmeli. |
| Pilot | Örnek içerikler ayrılmalı. 3–5 takımla kayıt, ilan, iletişim, forum ve moderasyon akışları gerçek cihazlarda denenmeli. |

## Doğrulama

Otomatik testler ilan, konu ve yanıt görsellerinin erişim kontrollerini de kapsıyor. Güncel sonuç için README'deki test komutunu çalıştırın. Yerelde 9 örnek ilan ve 3 konu var.

Örnek ortam değişkenleriyle yapılan Django yayın kontrolü, HSTS alt alan adı kapsamı ve tarayıcı ön yükleme listesi için iki uyarı verdi. Alan adı ve HTTPS kapsamı kesinleşince değerlendirilecek. Bu kontrol gerçek sunucuyu, e-posta teslimini veya PostgreSQL bağlantısını doğrulamaz.

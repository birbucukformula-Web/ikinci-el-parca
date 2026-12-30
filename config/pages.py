from pathlib import Path
from django.conf import settings
from django.http import Http404
from django.shortcuts import render

PAGES = {
    "hakkimizda": ("Hakkımızda", "Formuladan, Formula Student takımlarını, atölyeleri ve bireysel satıcıları bir araya getiren ücretsiz bir motor sporları platformudur. Yarış parçalarını bulabilir, elinizdeki ekipmanları listeleyebilir ve teknik deneyimlerinizi forumda paylaşabilirsiniz."),
    "iletisim": ("İletişim", "Bir ilan veya gönderiyle ilgili sorunları içeriğin altındaki bildirim düğmesinden iletebilirsiniz. Diğer taleplerinizde ilgili sayfanın adresini belirtin. Parola veya doğrulama bağlantısı göndermeyin."),
    "kosullar": ("Kullanım koşulları", "Üyelik için 18 yaşınızı doldurmanız ve kendi e-posta adresinizi doğrulamanız gerekir. Yalnızca yayımlama hakkınız bulunan içerikleri paylaşın. Gönderilerinizin platformda gösterilmesine izin verirsiniz.\n\nAlışveriş koşullarını taraflar kendi aralarında belirler. Formuladan ödeme almaz, teslimat yapmaz ve komisyon kesmez. Kurallara aykırı içerikler kaldırılabilir ve hesaplar engellenebilir."),
    "kvkk": ("KVKK aydınlatma metni", "Üyelik ve e-posta doğrulaması için hesap formlarından görünen ad ve e-posta adresi alınır. Görünen ad, isteğe bağlı şehir ve profil açıklaması, yayımlanan ilanlar, forum içerikleri ve bunlara eklediğiniz fotoğraflar herkese açıktır.\n\nİsteğe bağlı telefon numarası profil ayarlarında tutulur. Paylaşımı açarsanız giriş yapan üyeler numarayı yayındaki ilanlarınızdan görebilir. Telefon paylaşımı için verdiğiniz kararı Hesabım bölümünden değiştirebilirsiniz.\n\nRozet başvurusunda kurumun adı, web adresi ve işletmeler için vergi numarası değerlendirme amacıyla alınır. Bunlardan onaylanan ad ve rozet herkese gösterilir. Yetkili yöneticiler başvuruları ve şikâyetleri inceler.\n\nİşlem geçmişini incelemek için kayıt, giriş, ilan ve forum işlemlerinde hesap numarası, IP adresi, tarayıcı bilgisi ve zaman otomatik kaydedilir. Form beyanları ve telefon paylaşımı tercihleri için kullanıcı, metin sürümü, zaman ve IP kaydı tutulur.\n\nYayından önce veri sorumlusu, amaçlar, hukuki sebepler, alıcılar, saklama süreleri, toplama yöntemleri ve başvuru kanalları ekip tarafından tamamlanmalıdır."),
    "telefon": ("Telefon paylaşım rızası", "Telefon numaramın ilanlarım üzerinden benimle iletişim kurulması amacıyla oturum açmış üyelere gösterilmesine ve WhatsApp bağlantısında kullanılmasına izin veriyorum. Paylaşım isteğe bağlıdır. Hesabım sayfasındaki kutuyu kaldırıp kaydederek paylaşımı durdurabilirim. Daha önce numarayı görenlerin aldığı kopyalar silinmez."),
    "gizlilik": ("Çerezler ve gizlilik", "Oturumu sürdürmek ve form işlemlerini korumak için çerezler kullanılır. Tema tercihi tarayıcınızda saklanır. WhatsApp bağlantısını açarsanız ilgili hizmete yönlendirilirsiniz."),
    "ilan": ("İlan kuralları", "Yalnızca size ait veya satışına yetkili olduğunuz parçaları listeleyin. Bilinen hasarları ve kullanım geçmişini açıklayın. Çalıntı, sahte, satışı yasak ürünleri veya yanıltıcı teklifleri paylaşmayın. İlan metnine telefon ve kişisel adres yazmayın. Kapora göndermeyin.\n\nİlk fotoğrafta ürünü ve tarihli Formuladan notunu gösterin. Kullanılmış pilot ekipmanında darbe ve kaza geçmişini belirtin. Yeni üyeler ilk 14 gün içinde en fazla üç ilan oluşturabilir. İlk ilanlar, düzenlemeler ve şüpheli kayıtlar incelemeye gider."),
    "forum": ("Forum kuralları", "Sorularınızı uygun kategoride ve açıklayıcı başlıkla paylaşın. Hakaret, spam, izinsiz kişisel veri ve telif ihlali içeren gönderiler paylaşmayın. Teknik iddialarda kaynak ve sürüm belirtin. Uygunsuz içerikleri bildirin."),
}


def page(request, key):
    if key not in PAGES:
        raise Http404
    title, body = PAGES[key]
    if getattr(settings,"POLICY_DIR",None):
        body = (Path(settings.POLICY_DIR) / f"{key}.txt").read_text(encoding="utf-8")
    return render(request, "page.html", {"title":title, "body":body})

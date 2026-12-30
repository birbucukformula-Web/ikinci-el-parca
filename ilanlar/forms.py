import re
import unicodedata
from statistics import median
from django import forms
from .models import Ilan, SUBCATEGORIES


def normalize(text):
    folded = unicodedata.normalize("NFD",text.casefold().replace("ı","i"))
    return re.sub(r"[\W_]+", "", folded)


class ListingForm(forms.ModelForm):
    alt = forms.ChoiceField(label="Alt kategori")

    class Meta:
        model = Ilan
        fields = ["baslik","kategori","alt","durum","sehir","fiyat","marka","teknik","hasar","aciklama"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["alt"].choices = [("", "Seçin"), ("Diğer","Diğer")] + [
            (key, [(x,x) for x in subs]) for key,subs in SUBCATEGORIES.items()]
        self.fields["hasar"].help_text = "Kullanılmış pilot ekipmanında zorunlu. Bilmiyorsanız belirtin."

    def clean(self):
        data = super().clean()
        category, sub = data.get("kategori"), data.get("alt")
        if sub and sub != "Diğer" and sub not in SUBCATEGORIES.get(category, []):
            self.add_error("alt","Ana kategoriyle eşleşen bir alt kategori seçin.")
        if category != "Pilot Ekipmanları":
            data["hasar"] = ""
        if category == "Pilot Ekipmanları" and data.get("durum") != "Sıfır" and not data.get("hasar"):
            self.add_error("hasar","Darbe ve kaza geçmişini açıklayın.")
        return data


def review(item, mine):
    title, body = normalize(item.baslik), normalize(item.aciklama)
    previous = mine.exclude(pk=item.pk).filter(yayin__in=["Beklemede","Yayında"])
    reasons = []
    for old_title, old_body in previous.values_list("baslik","aciklama").iterator():
        same_title = normalize(old_title) == title
        same_body = normalize(old_body) == body
        if same_title and same_body:
            raise forms.ValidationError("Bu ilan zaten kayıtlı. Hesabım bölümünden düzenleyebilirsiniz.")
        if same_title or (same_body and len(body) >= 30):
            reasons = ["Benzer başlık veya açıklama"]
    others = Ilan.objects.exclude(sahip=item.sahip).filter(yayin="Yayında", kategori=item.kategori, alt=item.alt)
    if len(body) >= 30 and others.filter(aciklama__iexact=item.aciklama).exists():
        reasons.append("Başka satıcıyla aynı açıklama")
    prices = list(others.filter(fiyat__gt=0).order_by("-tarih").values_list("fiyat",flat=True)[:50])
    if item.fiyat is not None and len(prices) >= 3 and item.fiyat < median(prices) / 5:
        reasons.append("Benzer ilanlara göre düşük fiyat")
    if not mine.filter(yayin__in=["Yayında","Satıldı"]).exists():
        reasons.append("İlk ilan kontrolü")
    if item.kategori == "Pilot Ekipmanları" and item.durum != "Sıfır":
        reasons.append("Kullanılmış pilot ekipmanı")
    return ", ".join(reasons)

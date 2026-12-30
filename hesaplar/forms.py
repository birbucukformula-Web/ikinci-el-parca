from django import forms
from allauth.account.forms import SignupForm
from django.conf import settings
from django.db import transaction
from django.utils.html import format_html
from kayitlar.models import record
from .models import Profil, RizaKaydi, Basvuru


class Kayit(SignupForm):
    ad = forms.CharField(label="Görünen ad", max_length=64)

    kosullar = forms.BooleanField(label=format_html(
        '18 yaşımı doldurdum ve <a href="{}" target="_blank">kullanım koşullarını</a> kabul ediyorum.',
        '/bilgi/kosullar/'))
    aydinlatma = forms.BooleanField(label=format_html(
        '<a href="{}" target="_blank">KVKK aydınlatma metnini</a> okudum.', '/bilgi/kvkk/'))

    @transaction.atomic
    def save(self, request):
        user = super().save(request)
        Profil.objects.create(user=user, ad=self.cleaned_data["ad"])
        for key in ("kosullar","aydinlatma"):
            RizaKaydi.objects.create(user=user, tur=key, paylas=True,
                surum=settings.POLICY_VERSION, ip=request.META.get("REMOTE_ADDR"))
        record(request, user, "kayit")
        return user


class ProfileForm(forms.ModelForm):
    telefon = forms.RegexField(r"^5[0-9]{9}$", label="Telefon (5XXXXXXXXX)", required=False)

    class Meta:
        model = Profil
        fields = ["ad","sehir","bio","telefon","paylas"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.rozet in ("FS Takımı","İşletme"):
            self.fields["ad"].disabled = True

    def clean_telefon(self):
        value = self.cleaned_data["telefon"]
        if value and Profil.objects.exclude(pk=self.instance.pk).filter(telefon=value).exists():
            raise forms.ValidationError("Bu numara kullanılamıyor.")
        return value

    def clean(self):
        data = super().clean()
        if data.get("paylas") and not data.get("telefon"):
            self.add_error("telefon", "Paylaşmak için telefon numarası girin.")
        return data


class BadgeForm(forms.ModelForm):
    class Meta:
        model = Basvuru
        fields = ["tur","ad","kaynak","vergi"]

    def clean(self):
        data = super().clean()
        if data.get("tur") == "İşletme":
            value = data.get("vergi","")
            if not (value.isascii() and value.isdigit() and len(value)==10):
                self.add_error("vergi","10 haneli işletme vergi numarasını girin.")
        else:
            data["vergi"] = ""
        return data

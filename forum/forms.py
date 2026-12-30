import re
from django import forms
from ilanlar.views import photo
from .models import Konu, Yanit


class PostForm(forms.ModelForm):
    gorsel = forms.FileField(label="Görsel (isteğe bağlı, en fazla 8 MB)", required=False,
                              widget=forms.FileInput(attrs={"accept":"image/*"}))

    def clean_gorsel(self):
        file = self.cleaned_data.get("gorsel")
        if file:
            from PIL import Image
            try:
                return photo(file)
            except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
                raise forms.ValidationError("Geçerli bir görsel seçin. En fazla 8 MB ve 24 MP.")
        return None


class TopicForm(PostForm):
    tags = forms.CharField(label="Etiketler (virgülle ayırın, en fazla 5)", required=False, max_length=160)

    class Meta:
        model = Konu
        fields = ["kategori","baslik","metin","tags","gorsel"]

    def clean_tags(self):
        labels = [s.strip().lstrip("#").replace("İ","i").lower()
                  for s in self.cleaned_data["tags"].split(",") if s.strip()]
        if len(labels)>5 or any(not re.fullmatch(r"[\w-]{1,30}",s) for s in labels):
            raise forms.ValidationError("En fazla 5 etiket girin. Her biri 1–30 harf, sayı, tire veya alt çizgi içerebilir.")
        return list(dict.fromkeys(labels))


class ReplyForm(PostForm):
    class Meta:
        model = Yanit
        fields = ["metin","gorsel"]

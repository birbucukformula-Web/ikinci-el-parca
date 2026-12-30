from datetime import timedelta
from io import BytesIO
from uuid import uuid4

from PIL import Image, ImageOps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Count, F
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.urls import reverse
from forum.models import Konu
from moderasyon.limits import limit
from .forms import ListingForm, review
from .models import SUBCATEGORIES
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache

from kayitlar.models import record
from hesaplar.models import BADGES
from .models import CATEGORIES, CONDITIONS, Ilan, IlanGorsel


def published():
    return Ilan.objects.filter(yayin="Yayında", sahip__is_active=True).select_related(
        "sahip__profil").prefetch_related("gorseller")


def home(request):
    # Preserve incoming links from the original marketplace, including repeated filters.
    filters = {"q", "son", "grup", "kategori", "alt", "sehir", "durum", "rozet", "min", "max", "sira", "page"}
    if request.GET.keys() & filters:
        return redirect(reverse("index") + "?" + request.GET.urlencode())

    listings = published()
    topics = Konu.objects.filter(gizli=False, yazar__is_active=True)
    members = User.objects.filter(is_active=True).aggregate(
        total=Count("pk"), teams=Count("pk", filter=Q(profil__rozet="FS Takımı")))
    categories = [
        ("Motor & Aktarma", "Motor", "4"),
        ("Elektronik & EV", "Elektronik", "5"),
        ("Şasi & Süspansiyon", "Süspansiyon", "2"),
        ("Fren Sistemleri", "Fren", "3"),
        ("Jant & Lastik", "Jant & Lastik", "6"),
        ("Aerodinamik", "Aerodinamik", "8"),
        ("Alet & Atölye", "Atölye", "7"),
        ("Pilot Ekipmanları", "Pilot ekipmanları", "pist"),
    ]
    return render(request,"home.html",{
        "categories": categories,
        "latest": listings.order_by("-tarih","-pk")[:6],
        "stats": [(listings.count(),"Yayındaki ilan"),(members["total"],"Kayıtlı kullanıcı"),
                  (members["teams"],"Doğrulanmış takım"),(topics.count(),"Forum konusu")],
        "topics": topics.select_related("cozum__yazar","yazar__profil").annotate(
            answers=Count("yanitlar",filter=Q(yanitlar__gizli=False,yanitlar__yazar__is_active=True))
        ).order_by("-tarih","-pk")[:4],
    })


def index(request):
    params = request.GET
    active = published()
    items = active
    groups = {"Parçalar": CATEGORIES[:6], "Pilot ekipmanları": CATEGORIES[6:7], "Atölye": CATEGORIES[7:]}
    if params.get("son") and params.get("grup") in groups:
        items = items.filter(kategori__in=[c for c,_ in groups[params["grup"]]])
    for word in params.get("q", "").split()[:8]:
        items = items.filter(Q(baslik__icontains=word) | Q(marka__icontains=word) |
                             Q(aciklama__icontains=word) | Q(kategori__icontains=word) | Q(alt__icontains=word))
    for key, field in [("kategori","kategori"), ("alt","alt"), ("sehir","sehir"), ("durum","durum"),
                       ("rozet","sahip__profil__rozet")]:
        if params.get(key):
            items = items.filter(**{field+"__in":params.getlist(key)})
    for key, lookup in [("min","fiyat__gte"), ("max","fiyat__lte")]:
        value = params.get(key, "")
        if value.isdecimal() and len(value) <= 10:
            items = items.filter(**{lookup:int(value)})
    order = {"artan":F("fiyat").asc(nulls_last=True), "azalan":F("fiyat").desc(nulls_last=True)}
    page = Paginator(items.order_by(order.get(params.get("sira"), "-tarih"), "-pk"), 12).get_page(params.get("page"))
    counts = dict(active.values_list("kategori").annotate(n=Count("id")))
    return render(request, "index.html", {
        "subcategories":SUBCATEGORIES.get(params.get("kategori"),[]), "page":page, "groups":groups, "categories":[(name,icon,counts.get(name,0)) for name,icon in CATEGORIES],
        "cities":active.order_by("sehir").values_list("sehir",flat=True).distinct(),
        "badges":BADGES, "conditions":CONDITIONS, "selected":params.getlist("durum"),
        "total":active.count(), "p":params,
    })


@never_cache
def detail(request, pk):
    visible = Q(yayin__in=["Yayında","Satıldı"], sahip__is_active=True)
    if request.user.is_authenticated:
        visible |= Q(sahip=request.user)
    item = get_object_or_404(Ilan.objects.filter(visible), pk=pk)
    return render(request, "detail.html", {"item":item,"seller":getattr(item.sahip,"profil",None),"images":item.images})





def photo(upload):
    if upload.size > 8000000:
        raise ValueError
    with Image.open(upload) as im:
        if im.width * im.height > 24000000:
            raise ValueError
        im.thumbnail((1500,1500))
        out = BytesIO()
        ImageOps.exif_transpose(im).convert("RGB").save(out, "JPEG", quality=85)
        return ContentFile(out.getvalue(), name=uuid4().hex + ".jpg")


@login_required
@limit("ilan", 12, 10)
@transaction.atomic
def edit(request, pk=None):
    if request.method == "POST":
        User.objects.select_for_update().get(pk=request.user.pk)
    mine = Ilan.objects.filter(sahip=request.user)
    item = get_object_or_404(mine.select_for_update(), pk=pk, yayin__in=["Yayında","Beklemede"]) if pk else None
    form = ListingForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        uploads = request.FILES.getlist("photos")
        if not pk and request.user.date_joined > timezone.now()-timedelta(days=14) and mine.count() >= 3:
            form.add_error(None, "İlk iki haftada en fazla üç ilan verebilirsiniz.")
        elif not uploads and not (item and item.images):
            form.add_error(None, "Ürün ve bugünün tarihini gösteren en az bir fotoğraf ekleyin.")
        elif len(uploads) > 5:
            form.add_error(None, "En fazla 5 fotoğraf seçebilirsiniz.")
        else:
            try:
                obj = form.save(commit=False)
                obj.sahip = request.user
                obj.inceleme = review(obj, mine)
                photos = [photo(f) for f in uploads]
            except ValidationError as error:
                form.add_error(None, error)
            except (ValueError, OSError, Image.DecompressionBombError, SyntaxError):
                form.add_error(None, "Geçerli bir fotoğraf yükleyin (en fazla 8 MB ve 24 MP).")
            else:
                with transaction.atomic():
                    if obj.inceleme or pk:
                        obj.yayin = "Beklemede"
                        obj.inceleme = obj.inceleme or "İlan düzenlendi"
                        obj.gerekce = ""
                    else:
                        obj.yayin = "Yayında"
                    obj.save()
                    record(request, request.user, "ilan_duzenle" if pk else "ilan", obj.pk)
                    if photos:
                        obj.gorseller.all().delete()
                        for f in photos:
                            IlanGorsel.objects.create(ilan=obj, dosya=f)
                messages.success(request, "İlan kaydedildi. " + obj.yayin)
                return redirect("detail", obj.pk)
    return render(request, "form.html", {"form":form,"photos":True,"categories":SUBCATEGORIES,
        "title":"İlanı düzenle" if pk else "İlan ver"})


@login_required
@require_POST
def sold(request, pk):
    item = get_object_or_404(Ilan, pk=pk, sahip=request.user, yayin="Yayında")
    item.yayin = "Satıldı"
    item.save(update_fields=["yayin"])
    record(request, request.user, "satildi", item.pk)
    return redirect("detail", pk)

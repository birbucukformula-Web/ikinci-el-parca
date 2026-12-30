from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import transaction, IntegrityError
from .forms import ProfileForm, BadgeForm
from .models import Profil, RizaKaydi, Basvuru, Takim


def teams(request):
    from ilanlar.forms import normalize
    q = normalize(request.GET.get("q",""))
    rows = [t for t in Takim.objects.all() if q in normalize(f"{t.eski} {t.guncel} {t.universite}")]
    return render(request,"teams.html",{"teams":rows})


@login_required
def profile(request):
    obj, _ = Profil.objects.get_or_create(user=request.user, defaults={"ad":"Üye"})
    form = ProfileForm(request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
                if "paylas" in form.changed_data or "telefon" in form.changed_data:
                    RizaKaydi.objects.create(user=request.user, surum=settings.POLICY_VERSION,
                                            paylas=obj.paylas, ip=request.META.get("REMOTE_ADDR"))
        except IntegrityError:
            form.add_error("telefon","Bu numara kullanılamıyor.")
        else:
            messages.success(request,"Profiliniz güncellendi.")
            return redirect("profile")
    return render(request,"profile.html",{"form":form,"person":obj,
        "mine":request.user.ilan_set.order_by("-tarih"),
        "submission":Basvuru.objects.filter(user=request.user).order_by("-pk").first()})


@login_required
def apply_badge(request):
    if Basvuru.objects.filter(user=request.user,durum="Beklemede").exists():
        messages.info(request,"Bekleyen bir başvurunuz var.")
        return redirect("profile")
    form = BadgeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            User.objects.select_for_update().get(pk=request.user.pk)
            if not Basvuru.objects.filter(user=request.user,durum="Beklemede").exists():
                form.instance.user = request.user
                form.save()
                messages.success(request,"Başvuru incelemeye alındı.")
        return redirect("profile")
    return render(request,"form.html",{"form":form,"title":"Rozet başvurusu","badge":True})


def seller(request, pk):
    obj = get_object_or_404(Profil, user_id=pk,user__is_active=True)
    items = obj.user.ilan_set.filter(yayin="Yayında").prefetch_related("gorseller").order_by("-tarih")
    return render(request,"profile.html",{"person":obj, "mine":items, "public":True})

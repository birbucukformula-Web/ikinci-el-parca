from django.contrib.auth.decorators import login_required
from django.forms import modelform_factory
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from ilanlar.models import Ilan
from forum.models import Konu, Yanit
from .models import Bildirim
from .limits import limit
from django.db import transaction
from django.contrib.auth.models import User


@login_required
@limit("bildirim", 5, 10)
@transaction.atomic
def report(request, kind, pk):
    model = {"ilan":Ilan, "konu":Konu, "yanit":Yanit}.get(kind)
    if not model:
        return redirect("index")
    visible = {"ilan":{"yayin__in":["Yayında","Satıldı"],"sahip__is_active":True},
               "konu":{"gizli":False},"yanit":{"gizli":False,"konu__gizli":False}}
    obj = get_object_or_404(model,pk=pk,**visible[kind])
    form = modelform_factory(Bildirim,fields=["neden"])(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.instance.hedef = f"{kind} #{pk}"
        form.instance.bildiren = request.user
        User.objects.select_for_update().get(pk=request.user.pk)
        if Bildirim.objects.filter(bildiren=request.user, hedef=form.instance.hedef,incelendi=False).exists():
            messages.info(request,"Bu içerik için bildiriminiz zaten inceleniyor.")
        else:
            form.save()
            messages.success(request,"Bildiriminiz moderasyon ekibine iletildi.")
        return redirect("detail",pk) if model == Ilan else redirect("thread",getattr(obj,"konu_id",pk))
    return render(request,"form.html",{"form":form,"title":"İçeriği bildir"})

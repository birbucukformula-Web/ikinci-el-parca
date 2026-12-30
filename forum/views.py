from django.contrib.auth.decorators import login_required
from .forms import TopicForm, ReplyForm
from .models import Etiket
from django.db.models import Count, Q
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from kayitlar.models import record
from django.db import transaction
from .models import SECTIONS, Konu, Yanit


def topics(request):
    rows = Konu.objects.filter(gizli=False,yazar__is_active=True).select_related("yazar__profil","cozum","cozum__yazar").prefetch_related("etiketler").annotate(
        answers=Count("yanitlar",filter=Q(yanitlar__gizli=False,yanitlar__yazar__is_active=True))).order_by("-tarih")
    if request.GET.get("etiket"):
        rows = rows.filter(etiketler__ad=request.GET["etiket"])
    if request.GET.get("kategori"):
        rows = rows.filter(kategori=request.GET["kategori"])
    return render(request, "forum.html", {"topics":Paginator(rows,20).get_page(request.GET.get("page")),"sections":SECTIONS})


@login_required
def create(request):
    form = TopicForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.instance.yazar = request.user
        with transaction.atomic():
            topic = form.save()
            for label in form.cleaned_data["tags"]:
                topic.etiketler.add(Etiket.objects.get_or_create(ad=label)[0])
            record(request, request.user, "konu", topic.pk)
        return redirect("thread", topic.pk)
    return render(request,"form.html",{"form":form,"title":"Konu aç"})


def thread(request, pk):
    topic = get_object_or_404(Konu,pk=pk,gizli=False,yazar__is_active=True)
    form = ReplyForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and request.user.is_authenticated and form.is_valid():
        form.instance.yazar = request.user
        form.instance.konu = topic
        with transaction.atomic():
            reply = form.save()
            record(request, request.user, "yanit", reply.pk)
        return redirect("thread", pk)
    return render(request,"thread.html",{"topic":topic,"form":form,"replies":topic.yanitlar.filter(gizli=False,yazar__is_active=True).select_related("yazar__profil").annotate(votes=Count("oy")).order_by("pk")})


@login_required
@require_POST
def vote(request, pk):
    reply = get_object_or_404(Yanit,pk=pk,gizli=False,konu__gizli=False,yazar__is_active=True,konu__yazar__is_active=True)
    topic = reply.konu
    if "solve" in request.POST:
        if topic.yazar == request.user:
            topic.cozum = reply if topic.cozum != reply else None
            topic.save(update_fields=["cozum"])
    elif reply.oy.filter(pk=request.user.pk).exists():
        reply.oy.remove(request.user)
    else:
        reply.oy.add(request.user)
    return redirect("thread",topic.pk)

from django.db.models import Q
from django.http import FileResponse, Http404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from forum.models import Konu, Yanit
from ilanlar.models import IlanGorsel


def visible_image(user, name):
    if name.startswith("ilan/"):
        photos = IlanGorsel.objects.filter(dosya=name)
        if not user.has_perm("ilanlar.view_ilan"):
            allowed = Q(ilan__yayin__in=["Yayında", "Satıldı"], ilan__sahip__is_active=True)
            if user.is_authenticated:
                allowed |= Q(ilan__sahip=user)
            photos = photos.filter(allowed)
        photo = photos.first()
        if photo:
            return photo.dosya
    elif name.startswith("forum/"):
        topics = Konu.objects.filter(gorsel=name)
        if not user.has_perm("forum.view_konu"):
            topics = topics.filter(gizli=False, yazar__is_active=True)
        topic = topics.first()
        if topic:
            return topic.gorsel
        replies = Yanit.objects.filter(gorsel=name)
        if not user.has_perm("forum.view_yanit"):
            replies = replies.filter(gizli=False, yazar__is_active=True,
                                     konu__gizli=False, konu__yazar__is_active=True)
        reply = replies.first()
        if reply:
            return reply.gorsel
    raise Http404


@never_cache
@require_safe
def media_file(request, name):
    image = visible_image(request.user, name)
    try:
        return FileResponse(image.open("rb"))
    except FileNotFoundError as error:
        raise Http404 from error

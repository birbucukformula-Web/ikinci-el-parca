from datetime import timedelta
from functools import wraps
from django.db import transaction
from django.shortcuts import render
from django.utils import timezone
from .models import Sayac


def limit(action, maximum, minutes):
    def decorate(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if request.method == "POST" and request.user.is_authenticated:
                with transaction.atomic():
                    now = timezone.now()
                    counter, _ = Sayac.objects.select_for_update().get_or_create(
                        user=request.user, eylem=action, defaults={"baslangic":now})
                    end = counter.baslangic + timedelta(minutes=minutes)
                    if end <= now:
                        counter.baslangic = now
                        counter.adet = 0
                    elif counter.adet >= maximum:
                        response = render(request,"limit.html",{"end":end}, status=429)
                        response["Retry-After"] = max(1, int((end-now).total_seconds())+1)
                        return response
                    counter.adet += 1
                    counter.save()
            return view(request, *args, **kwargs)
        return wrapped
    return decorate

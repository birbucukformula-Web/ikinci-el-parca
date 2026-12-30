from ipaddress import ip_address

from django.conf import settings
from django.http import HttpResponseBadRequest


class ClientAddress:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.TRUST_NGINX:
            try:
                request.META["REMOTE_ADDR"] = str(ip_address(request.META.get("HTTP_X_REAL_IP", "")))
            except ValueError:
                return HttpResponseBadRequest()
        request.META.pop("HTTP_X_FORWARDED_FOR", None)
        return self.get_response(request)

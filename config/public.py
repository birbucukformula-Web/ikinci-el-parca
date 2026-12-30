from django.conf import settings


def site(request):
    page_name = request.resolver_match.url_name if request.resolver_match else ""
    return {"indexable":page_name in {"home","index","forum","thread","detail","guide","teams","chapter","page"} and not request.GET,
            "canonical":request.build_absolute_uri(request.path),
            "local_test_login": settings.ACCOUNT_EMAIL_VERIFICATION == "none",
            "preview": settings.DEBUG, "operator": settings.SITE_OPERATOR,
            "contact": settings.CONTACT_EMAIL, "version": settings.POLICY_VERSION}

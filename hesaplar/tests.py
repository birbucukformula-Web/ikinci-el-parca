from allauth.account.models import EmailAddress
from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Profil


@override_settings(ACCOUNT_EMAIL_VERIFICATION="none")
class LocalLoginTests(TestCase):
    def test_signup_without_email_does_not_grant_privileges(self):
        response = self.client.post(reverse("account_signup"), {
            "email": "student@sample.edu.tr", "ad": "Deneme",
            "password1": "ExampleLocal42!", "password2": "ExampleLocal42!",
            "kosullar": "on", "aydinlatma": "on",
        })
        self.assertRedirects(response, "/")
        user = User.objects.get(email="student@sample.edu.tr")
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        self.assertFalse(EmailAddress.objects.get(user=user).verified)
        self.assertFalse(user.is_staff or user.is_superuser or user.profil.rozet)
        self.assertFalse(mail.outbox)
        self.assertNotContains(self.client.get("/hesabim/"), "Yönetim paneli")
        self.assertEqual(self.client.get("/admin/").status_code, 302)

    def test_existing_unverified_admin_can_use_site_login(self):
        user = User.objects.create_superuser("localadmin", "admin@example.org", "ExampleLocal42!")
        Profil.objects.create(user=user, ad="Yönetici")
        EmailAddress.objects.create(user=user, email=user.email, primary=True, verified=False)
        response = self.client.post(reverse("account_login"), {
            "login": user.email, "password": "ExampleLocal42!",
        })
        self.assertRedirects(response, "/")
        self.assertContains(self.client.get("/hesabim/"), "Yönetim paneli")
        self.assertFalse(EmailAddress.objects.get(user=user).verified)
        for path in ("/admin/", "/admin/ilanlar/ilan/", "/admin/hesaplar/basvuru/",
                     "/admin/moderasyon/bildirim/", "/admin/forum/konu/", "/admin/auth/user/"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

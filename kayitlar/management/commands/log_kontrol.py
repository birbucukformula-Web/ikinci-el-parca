from django.core.management.base import BaseCommand, CommandError
from kayitlar.models import IslemLogu


class Command(BaseCommand):
    help = "İşlem kayıtlarının özet zincirini denetler."

    def handle(self, **options):
        previous = ""
        for entry in IslemLogu.objects.order_by("pk").iterator():
            if entry.digest(previous) != entry.ozet:
                raise CommandError(f"Kayıt sırası veya içeriği değişmiş: {entry.pk}")
            previous = entry.ozet
        self.stdout.write(f"Kontrol tamamlandı. Son özet: {previous or 'boş'}")

from django.db import migrations

# Ekip tarafından paylaşılan geçen sezon tablosu. Resmî 2027 kayıt listesi değildir.
ROWS = [
    ("TOBB ETU Racing","TOBB University of Economics and Technology"),
    ("DU Racing","Düzce University"),
    ("TGU Racing","Turkish-German University"),
    ("NUST Formula Student Team","National University of Sciences and Technology"),
    ("TU Istanbul Racing","Istanbul Technical University"),
    ("YTU Racing","Technical University of Yıldız"),
    ("ESTU Racing","Eskişehir Technical University"),
    ("1.5 Adana Formula Student Team","Çukurova Üniversitesi"),
    ("IKC Racing","Izmir Katip Celebi University"),
    ("ATU Racing","Adana Alparslan Turkes Science and Technology University"),
    ("Uludag Racing Formula SAE Team","Bursa Uludag University"),
    ("OzU Racing","Ozyegin University"),
    ("EMUFSC","Eastern Mediterranean University"),
    ("BAU Racing","Bahçeşehir Üniversitesi"),
    ("Karatay Racing","KTO Karatay University"),
    ("Şart","GİBTÜ"),
    ("Brawijaya Formula Team","Brawijaya University"),
    ("Kou Formula","Kocaeli Üniversitesi"),
    ("Konrul","Selçuk Üniversitesi"),
    ("SUAS","Sakarya Applied Science University"),
    ("EVR Tuiasi","Technical University Gheorghe Asachi Iasi"),
    ("Kou Formula. CV","Kocaeli Üniversitesi"),
]


def populate(apps,schema_editor):
    teams = apps.get_model("hesaplar","Takim")
    for name, school in ROWS:
        teams.objects.get_or_create(sezon=2026,eski=name,universite=school,
            defaults={"guncel":"1.5 Adana Temren" if name=="1.5 Adana Formula Student Team" else ""})


class Migration(migrations.Migration):
    dependencies = [("hesaplar","0004_takim")]
    operations = [migrations.RunPython(populate,migrations.RunPython.noop)]

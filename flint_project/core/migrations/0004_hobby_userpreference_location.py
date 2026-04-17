# Diese Migration fügt wirklich neue Dinge hinzu.
# Wird normal ausgeführt (kein --fake nötig).

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0003_add_hobby_and_userpreference_location"),
    ]

    operations = [
        migrations.AddField(
            model_name="userpreference",
            name="location",
            field=models.CharField(blank=True, max_length=100, verbose_name="Standort"),
        ),
        migrations.CreateModel(
            name="Hobby",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=200, verbose_name="Name")),
                ("description", models.TextField(blank=True, verbose_name="Beschreibung")),
                ("category", models.CharField(
                    choices=[
                        ("sportlich", "Sportlich"), ("kreativ", "Kreativ"),
                        ("musikalisch", "Musikalisch"), ("natur", "Natur"),
                        ("technisch", "Technisch"), ("sozial", "Sozial"),
                        ("kulinarisch", "Kulinarisch"), ("gaming", "Gaming"),
                    ],
                    max_length=50, verbose_name="Kategorie",
                )),
                ("location", models.CharField(max_length=200, verbose_name="Standort (Stuttgart)")),
                ("budget", models.IntegerField(
                    choices=[(1, "Kostenlos"), (2, "Niedrig"), (3, "Mittel"), (4, "Hoch")],
                    default=1, verbose_name="Budget",
                )),
                ("time_per_week", models.CharField(
                    choices=[("1", "Bis 1 Std."), ("2", "2-3 Std."), ("3", "3-5 Std."), ("4", "5+ Std.")],
                    default="2", max_length=20, verbose_name="Zeitaufwand/Woche",
                )),
                ("personality_fit", models.CharField(
                    choices=[("introvertiert", "Introvertiert"), ("extrovertiert", "Extrovertiert"), ("both", "Beides")],
                    default="both", max_length=20, verbose_name="Persönlichkeit",
                )),
                ("goal", models.CharField(
                    choices=[("spass", "Spaß"), ("leute", "Neue Leute"), ("entspannung", "Entspannung")],
                    max_length=50, verbose_name="Ziel",
                )),
            ],
            options={"verbose_name_plural": "Hobbys"},
        ),
    ]

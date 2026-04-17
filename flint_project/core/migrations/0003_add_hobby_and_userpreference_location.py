# Diese Migration beschreibt Tabellen die bereits in der DB existieren.
# Ausführen mit: python manage.py migrate core 0003 --fake

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0002_customuser_age_customuser_city_customuser_country"),
    ]

    operations = [
        migrations.CreateModel(
            name="Activity",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200, verbose_name="Titel")),
                ("description", models.TextField(blank=True, verbose_name="Beschreibung")),
                ("category", models.CharField(
                    choices=[
                        ("kreativ", "Kreativ"), ("sportlich", "Sportlich"),
                        ("technisch", "Technisch"), ("sozial", "Sozial"),
                        ("musikalisch", "Musikalisch"), ("natur", "Natur"),
                        ("kulinarisch", "Kulinarisch"), ("gaming", "Gaming"),
                    ],
                    max_length=50, verbose_name="Kategorie",
                )),
                ("location_type", models.CharField(
                    choices=[("indoor", "Indoor"), ("outdoor", "Outdoor"), ("both", "Beides")],
                    default="both", max_length=20, verbose_name="Indoor/Outdoor",
                )),
                ("budget_level", models.IntegerField(
                    choices=[(1, "Kostenlos"), (2, "Niedrig"), (3, "Mittel"), (4, "Hoch")],
                    default=1, verbose_name="Budget-Level",
                )),
                ("time_required", models.CharField(
                    choices=[("1", "Bis 1 Std."), ("2", "2-3 Std."), ("3", "3-5 Std."), ("4", "5+ Std.")],
                    default="1", max_length=20, verbose_name="Zeitaufwand",
                )),
                ("social_preference", models.CharField(
                    choices=[("solo", "Solo"), ("group", "Gruppe"), ("both", "Beides möglich")],
                    default="both", max_length=20, verbose_name="Solo/Gruppe",
                )),
                ("goal", models.CharField(
                    blank=True,
                    choices=[("spass", "Spaß"), ("leute", "Neue Leute"), ("entspannung", "Entspannung")],
                    max_length=50, null=True, verbose_name="Ziel",
                )),
                ("is_active", models.BooleanField(default=True, verbose_name="Aktiv/Inaktiv")),
            ],
            options={"verbose_name_plural": "Activities"},
        ),
        migrations.CreateModel(
            name="Event",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=200, verbose_name="Titel")),
                ("description", models.TextField(blank=True, verbose_name="Beschreibung")),
                ("location", models.CharField(max_length=255, verbose_name="Ort")),
                ("date_time", models.DateTimeField(verbose_name="Datum/Zeit")),
                ("activity", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="events", to="core.activity", verbose_name="Zugehörige Aktivität",
                )),
                ("creator", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="created_events", to=settings.AUTH_USER_MODEL, verbose_name="Ersteller",
                )),
                ("participants", models.ManyToManyField(
                    blank=True, related_name="joined_events",
                    to=settings.AUTH_USER_MODEL, verbose_name="Teilnehmer",
                )),
            ],
        ),
        migrations.CreateModel(
            name="UserPreference",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("personality_type", models.CharField(blank=True, max_length=50, verbose_name="Persönlichkeit")),
                ("intro_extro_detail", models.CharField(blank=True, max_length=20, verbose_name="Drinnen/Draußen/Egal")),
                ("budget_preference", models.IntegerField(default=1, verbose_name="Maximales Budget")),
                ("time_preference", models.CharField(blank=True, max_length=20, verbose_name="Zeit-Präferenz")),
                ("preferred_categories", models.JSONField(blank=True, default=list, verbose_name="Bevorzugte Kategorien")),
                ("preferred_goals", models.JSONField(blank=True, default=list, verbose_name="Ziele")),
                ("llm_search_query", models.TextField(blank=True, verbose_name="LLM Suchanfrage / Freitext")),
                ("user", models.OneToOneField(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="preferences", to=settings.AUTH_USER_MODEL,
                )),
            ],
        ),
        migrations.CreateModel(
            name="SavedActivity",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("saved_at", models.DateTimeField(auto_now_add=True, verbose_name="Gespeichert am")),
                ("activity", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="saved_by_users", to="core.activity", verbose_name="Aktivität",
                )),
                ("user", models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="saved_activities", to=settings.AUTH_USER_MODEL, verbose_name="Nutzer",
                )),
            ],
            options={"verbose_name_plural": "Saved Activities", "unique_together": {("user", "activity")}},
        ),
    ]

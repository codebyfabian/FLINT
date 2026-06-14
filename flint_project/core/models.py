from django.db import models

# Create your models here.

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings


class CustomUser(AbstractUser):
    age = models.IntegerField(default=0)
    country = models.CharField(max_length=100, default='')
    city = models.CharField(max_length=100, default='')
    profile_picture = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Profilbild")


class SavedActivity(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_activities', verbose_name="Nutzer")
    activity = models.ForeignKey('Hobby', on_delete=models.CASCADE, related_name='saved_by_users',
                                 verbose_name="Aktivität")
    saved_at = models.DateTimeField(auto_now_add=True, verbose_name="Gespeichert am")

    class Meta:
        # Verhindert, dass ein User dieselbe Aktivität versehentlich mehrfach speichert
        unique_together = ('user', 'activity')
        verbose_name_plural = "Saved Activities"

    def __str__(self):
        return f"{self.user.username} - {self.activity.name}"


class UserPreference(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='preferences')

    # Hier kommen die Felder rein, die im Preferences-HTML abgefragt werden
    personality_type = models.CharField(max_length=50, blank=True, verbose_name="Persönlichkeit")
    intro_extro_detail = models.CharField(max_length=20, blank=True, verbose_name="Drinnen/Draußen/Egal")
    location = models.CharField(max_length=100, blank=True, verbose_name="Standort")
    budget_preference = models.IntegerField(default=1, verbose_name="Maximales Budget")
    time_preference = models.CharField(max_length=20, blank=True, verbose_name="Zeit-Präferenz")

    # Für Mehrfachauswahlen wie Kategorien ("Kreativ", "Sportlich") oder Ziele kannst du
    # ein JSONField oder ein Textfeld mit kommagetrennten Werten nehmen:
    preferred_categories = models.JSONField(default=list, blank=True, verbose_name="Bevorzugte Kategorien")
    preferred_goals = models.JSONField(default=list, blank=True, verbose_name="Ziele")

    llm_search_query = models.TextField(blank=True, verbose_name="LLM Suchanfrage / Freitext")

    def __str__(self):
        return f"Präferenzen von {self.user.username}"


class Hobby(models.Model):
    CATEGORY_CHOICES = [
        ('sportlich', 'Sportlich'),
        ('kreativ', 'Kreativ'),
        ('musikalisch', 'Musikalisch'),
        ('natur', 'Natur'),
        ('technisch', 'Technisch'),
        ('sozial', 'Sozial'),
        ('kulinarisch', 'Kulinarisch'),
        ('gaming', 'Gaming'),
    ]

    BUDGET_CHOICES = [
        (1, 'Kostenlos'),
        (2, 'Niedrig'),
        (3, 'Mittel'),
        (4, 'Hoch'),
    ]

    TIME_CHOICES = [
        ('1', 'Bis 1 Std.'),
        ('2', '2-3 Std.'),
        ('3', '3-5 Std.'),
        ('4', '5+ Std.'),
    ]

    PERSONALITY_CHOICES = [
        ('introvertiert', 'Introvertiert'),
        ('extrovertiert', 'Extrovertiert'),
        ('both', 'Beides'),
    ]

    GOAL_CHOICES = [
        ('spass', 'Spaß'),
        ('leute', 'Neue Leute'),
        ('entspannung', 'Entspannung'),
    ]

    DAY_CHOICES = [
        ('Montag', 'Montag'),
        ('Dienstag', 'Dienstag'),
        ('Mittwoch', 'Mittwoch'),
        ('Donnerstag', 'Donnerstag'),
        ('Freitag', 'Freitag'),
        ('Samstag', 'Samstag'),
    ]

    name = models.CharField(max_length=200, verbose_name="Name")
    description = models.TextField(blank=True, verbose_name="Beschreibung")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, verbose_name="Kategorie")
    location = models.CharField(max_length=200, verbose_name="Standort")
    budget = models.IntegerField(choices=BUDGET_CHOICES, default=1, verbose_name="Budget")
    time_per_week = models.CharField(max_length=20, choices=TIME_CHOICES, default='2', verbose_name="Zeitaufwand/Woche")
    personality_fit = models.CharField(max_length=20, choices=PERSONALITY_CHOICES, default='both', verbose_name="Persönlichkeit")
    goal = models.CharField(max_length=50, choices=GOAL_CHOICES, verbose_name="Ziel")
    day_of_week = models.CharField(max_length=20, choices=DAY_CHOICES, default='Samstag', verbose_name="Wochentag")
    start_time = models.CharField(max_length=5, default='10:00', verbose_name="Startzeit")
    duration = models.IntegerField(default=120, verbose_name="Dauer (Minuten)")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Breitengrad")
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name="Längengrad")

    class Meta:
        verbose_name_plural = "Hobbys"

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"

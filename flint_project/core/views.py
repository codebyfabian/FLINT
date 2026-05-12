# Imports
import calendar
import json
from collections import defaultdict
from django.shortcuts import render, redirect
from .forms import CustomUserCreationForm
from .models import Event, Hobby
from django.db.models import Q
from django.contrib.auth.decorators import login_required # Für geschützte Ansichten, die nur für angemeldete Benutzer zugänglich sein sollen
from django.utils import timezone

# Create your views here.
@login_required
def home(request):
    recurring_hobbies = list(
        Hobby.objects.exclude(recurring_day='').values('name', 'recurring_day')
    )

    # Beispiel kontext, lässt Titel & Hero-Bild dynamisch setzen
    context = {
        "title": "Entdecke, wer du wirklich bist.",
        "app_name": "FLINT",
        "hero_image": "core/images/Profilbild.jpg",  # Pfad relativ zu static/
        "recurring_hobbies_json": json.dumps(recurring_hobbies),
    }
    return render(request, 'core/home.html', context)

@login_required
def calender(request):
    today = timezone.localdate()

    try:
        year = int(request.GET.get("year", today.year))
    except (TypeError, ValueError):
        year = today.year

    try:
        month = int(request.GET.get("month", today.month))
    except (TypeError, ValueError):
        month = today.month

    if month < 1 or month > 12:
        month = today.month

    # Keep year in a sane range to avoid invalid date creation.
    year = min(max(year, 1900), 2100)

    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1

    if month == 12:
        next_year, next_month = year + 1, 1
    else:
        next_year, next_month = year, month + 1

    weekday_map = {
        "mon": 0,
        "tue": 1,
        "wed": 2,
        "thu": 3,
        "fri": 4,
        "sat": 5,
        "sun": 6,
    }

    hobbies_by_weekday = defaultdict(list)
    recurring_hobbies = Hobby.objects.exclude(recurring_day="").values("name", "recurring_day")
    for hobby in recurring_hobbies:
        weekday_index = weekday_map.get(hobby["recurring_day"])
        if weekday_index is not None:
            hobbies_by_weekday[weekday_index].append(hobby["name"])

    day_items = defaultdict(list)

    month_events = (
        Event.objects.filter(
            Q(creator=request.user) | Q(participants=request.user),
            date_time__year=year,
            date_time__month=month,
        )
        .select_related("activity")
        .distinct()
    )

    for event in month_events:
        event_date = timezone.localtime(event.date_time).date()
        if event.activity_id:
            day_items[event_date].append(event.activity.title)
        else:
            day_items[event_date].append(event.title)

    month_calendar = calendar.Calendar(firstweekday=0)
    weeks = []
    for week in month_calendar.monthdatescalendar(year, month):
        week_cells = []
        for day_date in week:
            items_for_day = list(day_items[day_date])
            items_for_day.extend(hobbies_by_weekday.get(day_date.weekday(), []))

            # Preserve insertion order while removing duplicates.
            unique_items = list(dict.fromkeys(items_for_day))

            week_cells.append(
                {
                    "day": day_date.day,
                    "in_month": day_date.month == month,
                    "is_today": day_date == today,
                    "items": unique_items,
                }
            )
        weeks.append(week_cells)

    german_month_names = [
        "Januar",
        "Februar",
        "März",
        "April",
        "Mai",
        "Juni",
        "Juli",
        "August",
        "September",
        "Oktober",
        "November",
        "Dezember",
    ]

    context = {
        "app_name": "FLINT",
        "month_title": f"{german_month_names[month - 1]} {year}",
        "weeks": weeks,
        "prev_month": prev_month,
        "prev_year": prev_year,
        "next_month": next_month,
        "next_year": next_year,
    }
    return render(request, "core/calender.html", context)

def preferences(request):
    from django.shortcuts import render, redirect
    from django.contrib.auth.decorators import login_required
    from .models import UserPreference
    # Das Präferenz-Objekt für den Nutzer holen oder anlegen
    pref, created = UserPreference.objects.get_or_create(user=request.user)

    if request.method == "POST":
        # Intro/Extrovertiert + Drinnen/Draußen/Egal
        pref.personality_type = request.POST.get('personality_type', '')
        pref.intro_extro_detail = request.POST.get('intro_extro_detail', '')

        # Budget Slider (Slider geht z.B. von 0 bis 3. Wir korrigieren das aufs Model 1-4)
        budget_val = request.POST.get('budget', '1') # Default '1' vom Slider = 'Niedrig'
        pref.budget_preference = int(budget_val) + 1

        # Time Slider (Model erwartet String '1' bis '4')
        time_val = request.POST.get('time', '1')
        pref.time_preference = str(int(time_val) + 1)

        # Kategorien und Ziele lesen wir als kommagetrennte Liste ein
        categories_str = request.POST.get('categories', '')
        goals_str = request.POST.get('goals', '')

        pref.preferred_categories = [c.strip() for c in categories_str.split(',') if c.strip()]
        pref.preferred_goals = [g.strip() for g in goals_str.split(',') if g.strip()]

        # Was suchst du gerade (LLM Query)
        pref.llm_search_query = request.POST.get('llm_search_query', '')

        # Änderungen speichern
        pref.save()

        # Weiterleitung zur Home-Seite nach dem Speichern
        return redirect('home')

    context = {
        "app_name": "FLINT",
    }
    return render(request, "core/preferences.html", context)

def activities(request):
    context = {
        "app_name": "FLINT",
    }
    return render(request, "core/activities.html", context)

def settings(request):
    context = {
        "app_name": "FLINT",
    }
    return render(request, "core/settings.html", context)


def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():  # ist alles in Ordnung mit den einegebenen Daten?
            user = form.save() # speichern der Daten
            from django.contrib.auth import login
            login(request, user)
            return redirect('preferences')  # Nach erfolgreicher Registrierung zur Startseite weiterleiten
    else: # GET-Anfrage oder ungültige Form
        form = CustomUserCreationForm()  # Wenn die Form ungültig ist, wird sie mit Fehlern zurückgegeben

    return render(request, 'core/register.html', {'form': form}) #
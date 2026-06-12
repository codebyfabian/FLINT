import json
from pathlib import Path

from django.conf import settings as django_settings
from django.contrib.auth.decorators import login_required
# Imports
import calendar
import json
from collections import defaultdict
from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required
from .matching import get_hobby_recommendations
from django.http import JsonResponse
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import CustomUserCreationForm
from .models import UserPreference, Event, Hobby, Activity, SavedActivity


CATEGORY_ICONS = {
    "kreativ": "🎨",
    "sportlich": "🏃",
    "musikalisch": "🎵",
    "natur": "🌿",
    "technisch": "⚙️",
    "sozial": "💬",
    "kulinarisch": "🍳",
    "gaming": "🎮",
}

BUDGET_LABELS = {
    1: "Kostenlos",
    2: "Niedrig",
    3: "Mittel",
    4: "Hoch",
}

TIME_LABELS = {
    "1": "Bis 1 Std.",
    "2": "2-3 Std.",
    "3": "3-5 Std.",
    "4": "5+ Std.",
}


def load_activity_widgets():
    hobbies_file = Path(django_settings.BASE_DIR) / "hobbys.json"

    try:
        with hobbies_file.open(encoding="utf-8") as file_handle:
            raw_hobbies = json.load(file_handle)
    except FileNotFoundError:
        return []

    widgets = []
    for entry in raw_hobbies:
        fields = entry.get("fields", {})
        category = fields.get("category", "")
        time_value = str(fields.get("time_per_week", ""))
        widgets.append(
            {
                "id": entry.get("pk"),
                "name": fields.get("name", ""),
                "description": fields.get("description", ""),
                "category": category,
                "category_label": category.capitalize() if category else "Aktivität",
                "icon": CATEGORY_ICONS.get(category, "✨"),
                "location": fields.get("location", ""),
                "budget_label": BUDGET_LABELS.get(fields.get("budget"), "Budget"),
                "time_label": TIME_LABELS.get(time_value, "Zeitaufwand"),
                "day_of_week": fields.get("day_of_week", ""),
                "start_time": fields.get("start_time", ""),
                "duration": fields.get("duration", ""),
            }
        )

    return widgets

# Create your views here.
@login_required
def home(request):
    recommended_hobbies = get_hobby_recommendations(request.user, top_n=10)
    selected_activity_ids = list(
        request.user.saved_activities.values_list("activity_id", flat=True)
    )

    # Prepare the mini calendar from the user's saved hobbies only.
    recurring_hobbies = request.user.saved_activities.select_related("activity").all()
    recurring_hobbies_data = []

    # German to ISO weekday conversion for JS
    german_to_iso_weekday = {
        'Montag': 0,
        'Dienstag': 1,
        'Mittwoch': 2,
        'Donnerstag': 3,
        'Freitag': 4,
        'Samstag': 5,
        'Sonntag': 6,
    }

    for saved_activity in recurring_hobbies:
        hobby = saved_activity.activity
        iso_day = german_to_iso_weekday.get(hobby.day_of_week)
        if iso_day is not None:
            recurring_hobbies_data.append({
                'name': hobby.name,
                'recurring_day': ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'][iso_day],
                'start_time': hobby.start_time,
            })

    import json
    context = {
        "title": "Entdecke, wer du wirklich bist.",
        "app_name": "FLINT",
        "recommended_hobbies": recommended_hobbies,
        "selected_activity_ids": selected_activity_ids,
        "has_preferences": len(recommended_hobbies) > 0,
        "hero_image": "core/images/Profilbild.jpg",  # Pfad relativ zu static/
        "recurring_hobbies_json": json.dumps(recurring_hobbies_data),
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
        "Montag": 0,
        "Dienstag": 1,
        "Mittwoch": 2,
        "Donnerstag": 3,
        "Freitag": 4,
        "Samstag": 5,
        "Sonntag": 6,
    }

    hobbies_by_weekday = defaultdict(list)
    recurring_hobbies = Hobby.objects.all().values("name", "day_of_week")
    for hobby in recurring_hobbies:
        weekday_index = weekday_map.get(hobby["day_of_week"])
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

@login_required
def preferences(request):
    if request.method == "POST":
        personality_type = request.POST.get("personality_type", "both")
        budget = request.POST.get("budget", "1")
        time_per_week = request.POST.get("time_per_week", "1")
        search_query = request.POST.get("search_query", "")

        # Komma-getrennte Strings in Listen umwandeln, leere Strings abfangen
        categories_raw = request.POST.get("categories", "")
        goals_raw = request.POST.get("goals", "")
        categories_list = [c for c in categories_raw.split(",") if c]
        goals_list = [g for g in goals_raw.split(",") if g]

        # Slider-Wert 0-3 → Modell-Wert 1-4
        budget_value = int(budget) + 1
        time_value = str(int(time_per_week) + 1)

        pref, _ = UserPreference.objects.get_or_create(user=request.user)
        pref.personality_type = personality_type
        pref.budget_preference = budget_value
        pref.time_preference = time_value
        pref.preferred_categories = categories_list
        pref.preferred_goals = goals_list
        pref.llm_search_query = search_query
        pref.save()

        return redirect("home")

    # GET: bereits gespeicherte Präferenzen laden, damit die Auswahl erhalten bleibt.
    pref = UserPreference.objects.filter(user=request.user).first()
    context = {
        "app_name": "FLINT",
        "selected_personality": (pref.personality_type or "both") if pref else "both",
        # Slider im HTML laufen 0-3, im Modell 1-4 -> zurückrechnen.
        "budget_slider": (pref.budget_preference - 1) if pref else 1,
        "time_slider": (int(pref.time_preference) - 1) if pref and pref.time_preference else 1,
        "selected_categories": (pref.preferred_categories or []) if pref else [],
        "selected_goals": (pref.preferred_goals or []) if pref else [],
        "search_query": (pref.llm_search_query or "") if pref else "",
    }
    return render(request, "core/preferences.html", context)

@login_required
def activities(request):
    hobby_widgets = load_activity_widgets()
    selected_ids = set(request.user.saved_activities.values_list("activity_id", flat=True))

    selected_hobbies = [hobby for hobby in hobby_widgets if hobby["id"] in selected_ids]
    available_hobbies = [hobby for hobby in hobby_widgets if hobby["id"] not in selected_ids]

    context = {
        "app_name": "FLINT",
        "selected_hobbies": selected_hobbies,
        "available_hobbies": available_hobbies,
    }
    return render(request, "core/activities.html", context)


@login_required
@require_POST
def toggle_activity(request):
    hobby_id = request.POST.get("hobby_id")
    hobby = get_object_or_404(Hobby, pk=hobby_id)

    saved_activity = SavedActivity.objects.filter(user=request.user, activity=hobby).first()
    if saved_activity:
        saved_activity.delete()
        saved = False
    else:
        SavedActivity.objects.create(user=request.user, activity=hobby)
        saved = True

    return JsonResponse({
        "saved": saved,
        "hobby_id": hobby.id,
        "selected_count": request.user.saved_activities.count(),
    })

@login_required
def settings(request):
    if request.method == "POST":
        user = request.user

        new_email = request.POST.get("email", "").strip()
        if new_email and new_email != user.email:
            user.email = new_email

        new_password = request.POST.get("new_password", "").strip()
        if new_password:
            user.set_password(new_password)

        if request.FILES.get("profile_picture"):
            user.profile_picture = request.FILES["profile_picture"]

        user.save()

        # Session-Hash erneuern, sonst wird der User nach Passwortänderung ausgeloggt
        if new_password:
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)

        return redirect("settings")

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


@login_required
def calendar_events_api(request):
    """API-Endpoint für FullCalendar - gibt alle Events als JSON zurück"""
    events = []

    # # ===== EVENTS AUS DATENBANK =====
    # month_events = Event.objects.filter(
    #     Q(creator=request.user) | Q(participants=request.user)
    # ).select_related("activity")

    # for event in month_events:
    #     event_title = event.activity.title if event.activity else event.title
    #     events.append({
    #         'id': f'event-{event.id}',
    #         'title': event_title,
    #         'start': event.date_time.isoformat(),
    #         'location': event.location,
    #         'backgroundColor': '#ffe4d6',  # Pastell Lachsrosa
    #         'borderColor': '#ffd6cf',
    #         'textColor': '#8b5a2b',
    #         'extendedProps': {
    #             'location': event.location,
    #             'description': event.description,
    #         }
    #     })

    # ===== RECURRING HOBBIES (JEDEN WOCHENTAG) =====
    # Diese Schleife ist JETZT OUTSIDE der Event-Schleife!
    german_to_iso_weekday = {
        'Montag': 1,
        'Dienstag': 2,
        'Mittwoch': 3,
        'Donnerstag': 4,
        'Freitag': 5,
        'Samstag': 6,
        'Sonntag': 0,
    }

    recurring_hobbies = request.user.saved_activities.select_related("activity").all()
    for hobby in recurring_hobbies:
        hobby_activity = hobby.activity

        # Konvertiere deutschen Wochentag zu ISO-Wochentag
        day_num = german_to_iso_weekday.get(hobby_activity.day_of_week, None)
        if day_num is not None:
            events.append({
                'id': f'hobby-{hobby_activity.id}',
                'title': f'🎯 {hobby_activity.name}',
                'daysOfWeek': [str(day_num)],
                'startTime': hobby_activity.start_time or '10:00',
                'duration': f'{hobby_activity.duration}m',
                'backgroundColor': '#e7f3ff',  # Pastell Babyblau
                'borderColor': '#d4e8ff',
                'textColor': '#2c5aa0',
                'recurring': True,
                'extendedProps': {
                    'category': hobby_activity.category,
                    'location': hobby_activity.location,
                }
            })

    # ===== RETURN JETZT OUTSIDE ALLER SCHLEIFEN =====
    return JsonResponse(events, safe=False)

@login_required
def hobby_map(request):
    """Zeige Hobbys auf einer Leaflet-Karte an – umschaltbar zwischen allen
    Hobbys und nur den gespeicherten des Benutzers (diese werden hervorgehoben)."""
    saved_ids = set(
        request.user.saved_activities.values_list('activity_id', flat=True)
    )

    # Alle Hobbys mit gültigen Koordinaten laden
    hobbies = Hobby.objects.exclude(latitude__isnull=True).exclude(longitude__isnull=True)

    hobby_data = []
    for hobby in hobbies:
        hobby_data.append({
            'id': hobby.id,
            'name': hobby.name,
            'location': hobby.location,
            'latitude': float(hobby.latitude),
            'longitude': float(hobby.longitude),
            'category': hobby.category,
            'icon': CATEGORY_ICONS.get(hobby.category, '✨'),
            'day_of_week': hobby.day_of_week,
            'start_time': hobby.start_time,
            'budget': hobby.get_budget_display(),
            'time_per_week': hobby.get_time_per_week_display(),
            'is_saved': hobby.id in saved_ids,
        })

    saved_count = sum(1 for h in hobby_data if h['is_saved'])

    context = {
        'app_name': 'FLINT',
        'hobby_data': json.dumps(hobby_data),
        'has_hobbies': len(hobby_data) > 0,
        'saved_count': saved_count,
        'total_count': len(hobby_data),
    }
    return render(request, 'core/hobby_map.html', context)

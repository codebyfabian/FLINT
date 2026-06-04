import json
from pathlib import Path

from django.conf import settings as django_settings
from django.contrib.auth.decorators import login_required
# Imports
import calendar
import json
from collections import defaultdict
from django.shortcuts import render, redirect
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required
from .models import UserPreference
from .matching import get_hobby_recommendations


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
    recommended_hobbies = get_hobby_recommendations(request.user, top_n=5)
    context = {
        "title": "Entdecke, wer du wirklich bist.",
        "app_name": "FLINT",
        "recommended_hobbies": recommended_hobbies,
        "has_preferences": len(recommended_hobbies) > 0,
        "hero_image": "core/images/Profilbild.jpg",  # Pfad relativ zu static/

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

    context = {"app_name": "FLINT"}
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
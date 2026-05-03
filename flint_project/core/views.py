# Imports
from django.shortcuts import render, redirect
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required
from .models import UserPreference
from .matching import get_hobby_recommendations

# Create your views here.
@login_required
def home(request):
    recommended_hobbies = get_hobby_recommendations(request.user, top_n=5)
    context = {
        "title": "Entdecke, wer du wirklich bist.",
        "app_name": "FLINT",
        "recommended_hobbies": recommended_hobbies,
        "has_preferences": len(recommended_hobbies) > 0,
    }
    return render(request, 'core/home.html', context)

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

    context = {"app_name": "FLINT"}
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
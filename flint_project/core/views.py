# Imports
from django.shortcuts import render, redirect
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required # Für geschützte Ansichten, die nur für angemeldete Benutzer zugänglich sein sollen
from django.contrib.auth.decorators import login_required # Für geschützte Ansichten, die nur für angemeldete Benutzer zugänglich sein sollen

# Create your views here.
@login_required
def home(request):
    # Beispiel kontext, lässt Titel & Hero-Bild dynamisch setzen
    context = {
        "title": "Entdecke, wer du wirklich bist.",
        "app_name": "FLINT",
        "hero_image": "core/images/Profilbild.jpg",  # Pfad relativ zu static/
    }
    return render(request, 'core/home.html', context)

@login_required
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
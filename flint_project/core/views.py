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

def preferences(request):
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
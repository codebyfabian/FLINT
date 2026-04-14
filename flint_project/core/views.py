from django.shortcuts import render

# Create your views here.
from django.shortcuts import render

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
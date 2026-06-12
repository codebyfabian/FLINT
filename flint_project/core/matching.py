from .models import Hobby, UserPreference


def get_hobby_recommendations(user, top_n=10):
    """
    Gibt die top_n passendsten Hobbys für einen User zurück.
    Gibt eine leere Liste zurück wenn der User noch keine Präferenzen gespeichert hat.
    """
    try:
        pref = UserPreference.objects.get(user=user)
    except UserPreference.DoesNotExist:
        return []

    hobbies = Hobby.objects.all()
    scored = []

    for hobby in hobbies:
        score = 0

        # ── Kategorie-Match (+3 Punkte) ─────────────────────────────────────
        # preferred_categories ist eine Liste wie ["kreativ", "sportlich"]
        # Stärkste Gewichtung, weil das Interesse an einer Kategorie
        # die wichtigste Übereinstimmung für Hobbys ist.
        if pref.preferred_categories and hobby.category in pref.preferred_categories:
            score += 3

        # ── Ziel-Match (+2 Punkte) ───────────────────────────────────────────
        # Warum macht jemand ein Hobby? Spaß, Neue Leute, Entspannung.
        # Zweitwichtigste Dimension — motiviert die Aktivität.
        if pref.preferred_goals and hobby.goal in pref.preferred_goals:
            score += 2

        # ── Persönlichkeits-Match (+2 Punkte) ───────────────────────────────
        # "both" beim Hobby bedeutet: für alle geeignet → immer Punkte.
        # Sonst nur Punkte wenn personality_type des Nutzers übereinstimmt.
        if hobby.personality_fit == "both":
            score += 2
        elif pref.personality_type and hobby.personality_fit == pref.personality_type:
            score += 2

        # ── Budget-Match (+2 Punkte) ─────────────────────────────────────────
        # Harte Grenze: ein zu teures Hobby ist nicht empfehlenswert.
        # Nur Punkte wenn das Hobby <= Budget des Nutzers kostet.
        if pref.budget_preference and hobby.budget <= pref.budget_preference:
            score += 2

        # ── Zeit-Match (+1 Punkt) ────────────────────────────────────────────
        # Zeit ist flexibler als Budget, daher nur 1 Punkt.
        # time_per_week und time_preference sind Strings "1"–"4".
        if pref.time_preference and hobby.time_per_week <= pref.time_preference:
            score += 1

        # ── Freitext-Suche (+1 Punkt pro Treffer, max. 2) ───────────────────
        # Wörter aus der freien Sucheingabe des Nutzers werden gegen
        # Name und Beschreibung des Hobbys geprüft (einfache Teilstring-Suche).
        # Nur Wörter mit mehr als 3 Zeichen werden gewertet (filtert "und", "die" etc.)
        if pref.llm_search_query:
            query_words = [w.lower() for w in pref.llm_search_query.split() if len(w) > 3]
            text = (hobby.name + " " + hobby.description).lower()
            hits = sum(1 for word in query_words if word in text)
            score += min(hits, 2) *2

        scored.append((score, hobby))

    # Absteigend nach Score sortieren, bei Gleichstand alphabetisch nach Name
    scored.sort(key=lambda x: (-x[0], x[1].name))

    return [hobby for score, hobby in scored[:top_n]]

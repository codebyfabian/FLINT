# 🗺️ Hobby-Kartenfunktion

## Übersicht

Diese neue Funktion ermöglicht es dir, alle deine gespeicherten Aktivitäten auf einer interaktiven Karte anzuzeigen. Du kannst deine Hobbys geografisch visualisieren und schnell Standortinformationen abrufen.

## Zugriff auf die Karte

Es gibt zwei Möglichkeiten, um die Kartenseite zu erreichen:

### 1. Globe-Icon auf der Startseite
- Gehe zum Dashboard
- Klicke auf das 🌍 Globe-Icon unten links in der Seitenleiste

### 2. Globe-Icon auf der Aktivitäten-Seite
- Gehe zu "Aktivitäten"
- Klicke auf das 🌍 Globe-Icon neben der Anzahl deiner gebuchten Aktivitäten (oben rechts)

## Features

### Interaktive Leaflet.js-Karte
- Basiert auf OpenStreetMap (kostenlos, datenschutzfreundlich)
- Automatisches Zoomen auf deine Aktivitäten
- Standardmäßige Zentrierung auf Stuttgart

### Farbcodierung nach Kategorie
Jede Aktivität wird je nach Kategorie unterschiedlich farbig angezeigt:
- 🎨 **Kreativ** - Rot
- 🏃 **Sportlich** - Türkis
- 🎵 **Musikalisch** - Rosa
- 🌿 **Natur** - Blau
- ⚙️ **Technisch** - Hellblau
- 💬 **Sozial** - Rosa
- 🍳 **Kulinarisch** - Orange
- 🎮 **Gaming** - Violett

### Aktivitäts-Details
Klicke auf einen beliebigen Marker (farbiger Kreis) um folgende Informationen zu sehen:
- Name der Aktivität
- Ort/Standort
- Wochentag und Uhrzeit
- Budget-Level
- Zeitaufwand pro Woche

## Aktivitäten auf der Karte anzeigen

Damit eine Aktivität auf der Karte angezeigt wird:
1. Die Aktivität muss **gespeichert** sein (in deinen "Deine aktuellen Aktivitäten")
2. Sie muss **Breitengrad und Längengradkoordinaten** haben

### Koordinaten hinzufügen

Die Admin-Oberfläche erlaubt es, Koordinaten hinzuzufügen:
1. Gehe zur Django Admin-Seite (`/admin`)
2. Navigiere zu "Hobbys"
3. Bearbeite ein Hobby
4. Fülle die Felder "Breitengrad" und "Längengrad" aus
5. Beispiel: Stuttgart = 48.7758, 9.1829

## Technische Details

### Verwendet Technologien
- **Leaflet.js 1.9.4** - JavaScript-Kartenbibliothek
- **OpenStreetMap** - Kostenlose Kartendaten
- **Django** - Backend für Datenbereitstellung

### API-Endpoint
Die Karte erhält Daten über die `hobby_map` View:
- URL: `/karte/`
- Berechtigung: Anmeldung erforderlich
- Daten: JSON mit Koordinaten aller gespeicherten Hobbys

## Responsives Design

Die Kartenseite passt sich an alle Bildschirmgrößen an:
- **Desktop**: Volle 600px Kartenhöhe
- **Tablet**: 400px Kartenhöhe
- **Mobil**: 300px Kartenhöhe

## Datenschutz

- Basiert auf **OpenStreetMap** - keine Google-Abhängigkeit
- Keine API-Keys erforderlich
- Deine Aktivitäten sind nur für dich sichtbar (geschützt durch Login)

## Zukünftige Verbesserungen

Mögliche Features für später:
- [ ] Routenplanung zwischen Aktivitäten
- [ ] Filterung nach Kategorie
- [ ] Ereignisbasierte Marker
- [ ] Geolocation für deine aktuelle Position
- [ ] Clustering von Markern bei Zoom-Out
- [ ] Export als PDF oder Bild


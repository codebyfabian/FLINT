# 🚀 Django Server starten

## Schnelle Anleitung

Wenn du den Django Development Server starten möchtest, folge diesen Schritten:

### Methode 1: PowerShell (empfohlen)

1. **Öffne PowerShell** und navigiere zum Projekt:
```powershell
cd C:\Users\EZ9A1NH\PycharmProjects\flint
```

2. **Aktiviere das Virtual Environment:**
```powershell
.\.venv\Scripts\Activate.ps1
```

3. **Navigiere zum Django-Projekt:**
```powershell
cd flint_project
```

4. **Starte den Server:**
```powershell
python manage.py runserver
```

Der Server läuft dann unter: **http://127.0.0.1:8000/**

### Methode 2: Alle Schritte auf einmal

```powershell
cd C:\Users\EZ9A1NH\PycharmProjects\flint ; .\.venv\Scripts\Activate.ps1 ; cd flint_project ; python manage.py runserver
```

---

## Häufige Fehler

### ❌ "Python wurde nicht gefunden"
**Lösung:** Das Virtual Environment ist nicht aktiviert. Führe zuerst aus:
```powershell
.\.venv\Scripts\Activate.ps1
```

### ❌ "ModuleNotFoundError: No module named 'django'"
**Lösung:** Virtual Environment nicht aktiv. Siehe oben.

### ❌ "Port 8000 bereits in Verwendung"
**Lösung:** Starte den Server auf einem anderen Port:
```powershell
python manage.py runserver 8001
```

---

## Datenbank-Migrationen

Wenn du Änderungen an den Models machst:

1. **Erstelle eine Migration:**
```powershell
python manage.py makemigrations
```

2. **Wende die Migration an:**
```powershell
python manage.py migrate
```

---

## Admin-Panel

Nach dem Server-Start kannst du das Django Admin-Panel öffnen:

- **URL:** http://127.0.0.1:8000/admin
- **Superuser erstellen (falls nicht vorhanden):**
```powershell
python manage.py createsuperuser
```

---

## Server beenden

Um den Server zu beenden:
- Drücke `Ctrl + C` in der PowerShell


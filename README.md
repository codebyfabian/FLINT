# flint
Flint ist eine Web-App, die jungen Menschen mithilfe von KI passende Hobbys und Aktivitäten auf Basis von Interessen, Persönlichkeit, Budget und verfügbarem Zeitaufwand vorschlägt.

# Models bearbeiten
!!Nach jeder Änderung in der models.py den Bauplan erstellen!!

python manage.py makemigrations
python manage.py migrate    

#Userpräferenzen
die Userpräferenzen werden in der Datenbank über das Model UserPreference gespeichert.

1. Abrufen über das Formular (POST-Request): Sobald User seine Präferenzen absendet, werden die Daten an den View preferences in der Datei core/views.py per POST geschickt.
2. Verknüpfung mit dem Benutzer: Der View holt sich das bereits existierende Präferenz-Objekt des eingeloggten Nutzers oder erstellt ein neues (mittels UserPreference.objects.get_or_create(user=request.user)). Das Model hat eine OneToOneField-Verknüpfung zum jeweiligen Nutzermodell.
3. Verarbeiten der Formulardaten: Im View (core/views.py) werden die einzelnen Felder ausgelesen und für die Datenbank aufbereitet:
4. 
Speichern: Zuletzt werden all diese Zuweisungen mit pref.save() in der SQLite-Datenbank abgespeichert. Anschließend wird man auf die Home-Seite (redirect('home')) weitergeleitet.
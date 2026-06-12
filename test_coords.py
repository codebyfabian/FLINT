import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'flint_project.settings')
django.setup()

from core.models import Hobby

# Alle Hobbys mit Koordinaten abfragen
hobbies_with_coords = Hobby.objects.exclude(latitude__isnull=True, longitude__isnull=True)
print(f"✓ {hobbies_with_coords.count()} Hobbys haben Koordinaten")

# Beispiele anzeigen
for hobby in hobbies_with_coords[:5]:
    print(f"  - {hobby.name}: {hobby.latitude}, {hobby.longitude}")


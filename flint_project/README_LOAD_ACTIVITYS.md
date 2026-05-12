# Load Activities Into Calendar (Current Setup)

This guide explains how to make activities appear in the dashboard calendar right now.

## What is supported at the moment

- The calendar highlights recurring weekdays from Hobby entries.
- Example: if a hobby has recurring_day = fri, it appears on every Friday in the month view.
- This is currently global hobby data (not per-user subscriptions yet).

## 1) Run migrations

From the Django project folder (where manage.py is):

python3 manage.py migrate

## 2) Load hobby data fixture

Load sample hobbies (including some recurring weekdays):

python3 manage.py loaddata hobbys.json

## 3) Verify data exists

Check total hobbies and recurring weekday counts:

python3 manage.py shell -c "from core.models import Hobby; print('total', Hobby.objects.count()); print('friday', Hobby.objects.filter(recurring_day='fri').count()); print('with_day', Hobby.objects.exclude(recurring_day='').count())"

Expected result after fixture load:
- total: 100
- friday: at least 1
- with_day: at least 5

## 4) Add or change a Friday activity manually

Option A: Django admin

1. Start server:
   python3 manage.py runserver
2. Open admin and log in.
3. Go to Hobby.
4. Open a hobby.
5. Set field Wochentag (wiederkehrend) to Freitag.
6. Save.

Option B: Terminal (quick)

Set hobby with primary key 2 to Friday:

python3 manage.py shell -c "from core.models import Hobby; h=Hobby.objects.get(pk=2); h.recurring_day='fri'; h.save(); print(h.name, h.recurring_day)"

## 5) Open dashboard calendar

- Go to dashboard home page.
- The calendar panel will highlight recurring days.
- Hover a highlighted day to see hobby names.

## Troubleshooting

- If calendar shows nothing:
  - Confirm hobby count is not zero.
  - Confirm at least one hobby has recurring_day set.
  - Reload the page after saving admin changes.

- If migrate fails:
  - Confirm you are in the folder containing manage.py.

## Related files

- core/models.py (Hobby.recurring_day)
- core/views.py (passes recurring hobbies to template)
- core/templates/core/home.html (calendar rendering)
- core/static/core/css/home.css (calendar styling)
- core/migrations/0005_hobby_recurring_day.py (schema change)

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0004_hobby_userpreference_location"),
    ]

    operations = [
        migrations.AddField(
            model_name="hobby",
            name="recurring_day",
            field=models.CharField(
                blank=True,
                choices=[
                    ("mon", "Montag"),
                    ("tue", "Dienstag"),
                    ("wed", "Mittwoch"),
                    ("thu", "Donnerstag"),
                    ("fri", "Freitag"),
                    ("sat", "Samstag"),
                    ("sun", "Sonntag"),
                ],
                default="",
                max_length=3,
                verbose_name="Wochentag (wiederkehrend)",
            ),
        ),
    ]

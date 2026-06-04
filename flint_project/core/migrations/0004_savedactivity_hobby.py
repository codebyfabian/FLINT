from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_customuser_profile_picture'),
    ]

    operations = [
        migrations.AlterField(
            model_name='savedactivity',
            name='activity',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='saved_by_users', to='core.hobby', verbose_name='Aktivität'),
        ),
    ]
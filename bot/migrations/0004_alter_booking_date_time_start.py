from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bot', '0003_alter_room_calendar_id'),
    ]

    operations = [
        migrations.AlterField(
            model_name='booking',
            name='date_time_start',
            field=models.DateTimeField(unique=True),
        ),
    ]

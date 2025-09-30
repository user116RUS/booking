from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bot', '0006_service_repeat_servicecategory_room_offer'),
    ]

    operations = [
        migrations.AlterField(
            model_name='offer',
            name='discount',
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name='Скидка (не обязательно)'),
        ),
    ]

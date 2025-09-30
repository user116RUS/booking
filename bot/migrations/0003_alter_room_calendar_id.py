from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bot', '0002_remove_customer_order_customer_order'),
    ]

    operations = [
        migrations.AlterField(
            model_name='room',
            name='calendar_id',
            field=models.CharField(max_length=300, verbose_name='CalendarID'),
        ),
    ]

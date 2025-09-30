from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bot', '0008_alter_offer_discount'),
    ]

    operations = [
        migrations.AlterField(
            model_name='service',
            name='repeat',
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name='Каждые сколько дней нужно повторять услугу?'),
        ),
    ]

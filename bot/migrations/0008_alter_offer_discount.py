from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bot', '0007_alter_offer_discount'),
    ]

    operations = [
        migrations.AlterField(
            model_name='offer',
            name='discount',
            field=models.PositiveIntegerField(blank=True, null=True, verbose_name='Скидка в % (не обязательно)'),
        ),
    ]

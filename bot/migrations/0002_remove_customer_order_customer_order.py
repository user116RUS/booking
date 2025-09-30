from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bot', '0001_initial'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='customer',
            name='order',
        ),
        migrations.AddField(
            model_name='customer',
            name='order',
            field=models.ManyToManyField(blank=True, to='bot.service', verbose_name='Корзина выбранных услуг'),
        ),
    ]

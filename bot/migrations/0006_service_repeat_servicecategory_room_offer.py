from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('bot', '0005_alter_service_photo'),
    ]

    operations = [
        migrations.AddField(
            model_name='service',
            name='repeat',
            field=models.DateField(blank=True, null=True, verbose_name='Каждые сколько дней нужно повторять услугу?'),
        ),
        migrations.AddField(
            model_name='servicecategory',
            name='room',
            field=models.ManyToManyField(blank=True, to='bot.room', verbose_name='Корзина выбранных услуг'),
        ),
        migrations.CreateModel(
            name='Offer',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('discount', models.PositiveIntegerField(blank=True, null=True, verbose_name='Скидка')),
                ('date', models.DateField(verbose_name='День, когда нужно повторить')),
                ('customer', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='offer', to='bot.customer', verbose_name='Клиент')),
                ('service', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, to='bot.service', verbose_name='Услуга')),
            ],
            options={
                'verbose_name': 'Повтор услуги',
                'verbose_name_plural': 'Повторы',
            },
        ),
    ]

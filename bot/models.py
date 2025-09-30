import os

from django.conf import settings
from django.db import models
from django.db.models import CharField

from bot import GCalendarAPI, GSheetsAPI, logger


class Room(models.Model):
    """Model for rooms."""

    name = models.CharField(max_length=100, verbose_name='Название')
    info = models.CharField(max_length=200, verbose_name='Описание')
    calendar_id = models.CharField(max_length=300, verbose_name='CalendarID')
    open_time = models.TimeField(verbose_name="Время открытия")
    close_time = models.TimeField(verbose_name="Время закрытия")

    def __str__(self) -> CharField:
        """
        Returns a string representation of the object.

        :return: A string representing the name of the object.
        :rtype: CharField
        """
        return self.name

    class Meta:
        verbose_name = "Комната/филиал"
        verbose_name_plural = "Комнаты/филиалы"


class ServiceCategory(models.Model):
    name = models.CharField(max_length=50, verbose_name='Имя', primary_key=True)
    room = models.ManyToManyField(
        Room,
        blank=True,
        verbose_name='Корзина выбранных услуг')
    update_date = models.DateField(auto_now=True)

    def __str__(self) -> CharField:
        return self.name

    class Meta:
        verbose_name = "Категория услуг"
        verbose_name_plural = "Категории услуг"


class Service(models.Model):
    name = models.CharField(max_length=50, verbose_name='Название')
    info = models.CharField(max_length=150, verbose_name='Информация')
    category = models.ForeignKey(
        ServiceCategory,
        null=True,
        on_delete=models.SET_NULL,
        related_name='service',
        verbose_name='Категория'
    )
    photo = models.ImageField(upload_to='img/%Y/%m/%d/', null=True, blank=True,)
    price = models.PositiveIntegerField(
        null=True, blank=True, verbose_name='Цена')
    duration = models.PositiveIntegerField(
        null=False, blank=False, verbose_name='Длительность (мин)')
    update_date = models.DateField(auto_now=True)
    repeat = models.PositiveIntegerField(
        verbose_name='Каждые сколько дней нужно повторять услугу?',
        null=True,
        blank=True,
    )

    def __str__(self) -> CharField:
        return self.name

    class Meta:
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"


class Customer(models.Model):
    telegram_id = models.CharField(max_length=50, primary_key=True)
    phone_number = models.CharField(
        max_length=15,
        null=True,
        blank=True,
        verbose_name='Номер телефона',
    )
    name = models.CharField(max_length=100, verbose_name='Имя')
    update_date = models.DateField(auto_now=True)
    order = models.ManyToManyField(
        Service,
        blank=True,
        verbose_name='Корзина выбранных услуг'
    )
    is_admin = models.BooleanField(default=False)

    def __str__(self) -> CharField:
        return self.name

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"


class Doer(models.Model):
    telegram_id = models.CharField(max_length=50, primary_key=True)
    name = models.CharField(max_length=100, verbose_name='Имя')
    services = models.ManyToManyField(
        Service,
        blank=True,
        related_name='doers',
        verbose_name='Услуги'
    )

    def __str__(self) -> CharField:
        return self.name

    class Meta:
        verbose_name = "Исполнитель"
        verbose_name_plural = "Исполнители услуг"


class Goods(models.Model):
    name = models.CharField(
        max_length=50, primary_key=True, verbose_name='Название')
    info = models.CharField(max_length=150, verbose_name='Описание')
    photo = models.ImageField(upload_to='img/%Y/%m/%d/')
    price = models.PositiveIntegerField(verbose_name='Цена')
    update_date = models.DateField(auto_now=True)

    def __str__(self) -> CharField:
        return self.name

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"


class Booking(models.Model):
    """Model for bookings"""

    customer = models.ForeignKey(
        Customer, on_delete=models.SET_NULL, related_name='booking', null=True)
    service = models.ManyToManyField(
        Service, related_name='booking')
    room = models.ForeignKey(
        Room, on_delete=models.SET_NULL, related_name='booking', null=True)
    doer = models.ForeignKey(
        Doer, on_delete=models.SET_NULL, related_name='booking', null=True)
    date_time_start = models.DateTimeField(auto_now=False, auto_now_add=False, unique=True)
    date_time_end = models.DateTimeField(auto_now=False, auto_now_add=False)
    adding_time = models.DateTimeField(auto_now_add=True)

    def delete(self, *args, **kwargs):
        calendar_id = self.room.calendar_id
        result = GCalendarAPI.delete_event_by_start_time(calendar_id, self.date_time_start)

        GSheetsAPI.cancel_booking(self.pk)
        logger.info(result)
        super().delete(*args, **kwargs)

    def update(self, date):
        ...

    class Meta:
        verbose_name = 'Запись'
        verbose_name_plural = 'Записи'


class Offer(models.Model):
    """ Offer for repeat service. """

    service = models.ForeignKey(
        Service,
        verbose_name='Услуга',
        on_delete=models.SET_NULL,
        null=True
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        verbose_name='Клиент',
        related_name='offer',
        null=True
    )
    discount = models.PositiveIntegerField(
        verbose_name='Скидка в % (не обязательно)',
        blank=True,
        null=True,
    )

    date = models.DateField(verbose_name='День, когда нужно повторить')

    def __str__(self) -> CharField:
        """
        Returns a string representation of the object.

        :return: A string representing the name of the object.
        :rtype: CharField
        """
        return self.service.name

    class Meta:
        verbose_name = 'Повтор услуги'
        verbose_name_plural = 'Повторы'

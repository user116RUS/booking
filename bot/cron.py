import pytz

from datetime import datetime, timedelta
from django.utils import timezone
from django.conf import settings

from bot import bot, logger
from bot.models import Booking
from bot.keyboards import GO_TO_MENU_MARKUP

moscow_tz = pytz.timezone('Europe/Moscow')


def send_morning_reminders():
    today = timezone.now().date()
    bookings = Booking.objects.filter(date_time_start__date=today)
    for booking in bookings:
        chat_id = booking.customer.telegram_id
        message = (
            f'Доброе уторо! Напоминаю о записи сегодня в {booking.date_time_start.astimezone(moscow_tz).strftime("%H:%M")}'
            f'\nЕсли не сможете, отмените запись через в "главном меню" -> "мои записи"'
        )
        bot.send_message(chat_id=chat_id, text=message, reply_markup=GO_TO_MENU_MARKUP)


def send_hourly_reminders():
    now = timezone.now()
    now_moscow = now.astimezone(moscow_tz)
    next_hour_start = now_moscow + timedelta(hours=1, seconds=-now_moscow.second,
                                             microseconds=-now_moscow.microsecond)

    bookings = Booking.objects.filter(
        date_time_start=next_hour_start,
    )

    for booking in bookings:
        chat_id = booking.customer.telegram_id
        date_time_start = booking.date_time_start.astimezone(moscow_tz)
        message = (
            f'Напоминание о записи через час в {date_time_start.strftime("%H:%M")}'
            f'\nЕсли не сможете, отмените запись через в "главном меню" -> "мои записи"'
        )
        bot.send_message(chat_id=chat_id, text=message, reply_markup=GO_TO_MENU_MARKUP)

        logger.info(f'Send reminder to {chat_id}')

    past_bookings = Booking.objects.filter(date_time_end__lt=now)
    past_bookings.delete()

    logger.info(f'Deleted booking')


def check_cron():
    bot.send_message(settings.OWNER_ID, 'Gh!')

import random

import pytz
from django.core.management.base import BaseCommand
from django.utils import timezone

from bot import bot, logger
from bot.models import Booking
from bot.keyboards import GO_TO_MENU_MARKUP

moscow_tz = pytz.timezone('Europe/Moscow')

emojis = ['☀️', '🌻', '👋', '🔆', '🌅']


class Command(BaseCommand):
    help = 'Command for morning reminder'

    def handle(self, *args: str, **options: str) -> None:
        today = timezone.now().date()
        bookings = Booking.objects.filter(date_time_start__date=today)
        day_emoji = emojis[random.randint(0, 4)]
        for booking in bookings:
            chat_id = booking.customer.telegram_id
            message = (
                f'{day_emoji} Доброе уторо!'
                f' Напоминаю о записи сегодня в {booking.date_time_start.astimezone(moscow_tz).strftime("%H:%M")}'
                f'\nЕсли не сможете, отмените запись через в "главном меню" -> "мои записи"'
            )
            bot.send_message(chat_id=chat_id, text=message, reply_markup=GO_TO_MENU_MARKUP)

        logger.info(f'Successful sent morning reminders')

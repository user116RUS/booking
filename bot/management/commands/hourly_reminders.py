import pytz

from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone


from bot import bot, logger
from bot.models import Booking
from bot.keyboards import GO_TO_MENU_MARKUP

moscow_tz = pytz.timezone('Europe/Moscow')


class Command(BaseCommand):
    help = 'Command for hourly remind'

    def handle(self, *args: str, **options: str) -> None:

        now = timezone.now()
        now_moscow = now.astimezone(moscow_tz)
        next_hour_start = now_moscow + timedelta(hours=1, seconds=-now_moscow.second,
                                                 microseconds=-now_moscow.microsecond)

        bookings = Booking.objects.filter(
            date_time_start=next_hour_start,
        )
        try:
            for booking in bookings:
                chat_id = booking.customer.telegram_id
                date_time_start = booking.date_time_start.astimezone(moscow_tz)
                message = (
                    f'🚘 Напоминание о записи через час в {date_time_start.strftime("%H:%M")}'
                    f'\nЕсли не сможете, отмените запись через в "главном меню" -> "мои записи"'
                )
                bot.send_message(chat_id=chat_id, text=message, reply_markup=GO_TO_MENU_MARKUP)

                logger.info(f'Send reminder to {chat_id}')

        except Exception as e:
            logger.error(e)

        past_bookings = Booking.objects.filter(date_time_end__lt=now)
        past_bookings.delete()

        logger.info(f'Deleted booking')

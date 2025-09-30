import pytz
from django.core.management.base import BaseCommand
from django.utils import timezone

from bot import bot, logger
from bot.models import Offer
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

moscow_tz = pytz.timezone('Europe/Moscow')


class Command(BaseCommand):
    help = 'Command for sending offer reminder'

    def handle(self, *args: str, **options: str) -> None:
        today = timezone.now().date()
        offers = Offer.objects.filter(date=today)

        for offer in offers:
            try:
                service = offer.service
                customer = offer.customer

                markup = InlineKeyboardMarkup()
                agree = InlineKeyboardButton(text='Записаться! ➡️', callback_data=f'view-service_{service.pk}')
                remind_later = InlineKeyboardButton(
                    text='Напомнить поезже ⏰',
                    callback_data=f'remind-later_{offer.pk}'
                )
                markup.add(agree).add(remind_later)

                message = (
                    f'Доброе утро ☀️\n\nСпешу напомнить, что вам пора повторить услугу *{service.name}*'
                    f'\nВ прошлый раз услуга была оказана _{service.repeat}_ дней назад'
                    f'\n\nДавайте запишемся пока не забыли!'
                )

                bot.send_message(chat_id=customer.telegram_id, text=message, reply_markup=markup)
            except Exception as e:
                logger.error(e)

    logger.info(f'Successful sent repeat reminders')

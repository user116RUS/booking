import datetime
import pytz

from django.utils import timezone
from telebot.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from bot import bot
from bot.keyboards import GO_TO_MENU, GO_TO_MENU_MARKUP, DELETE_BOOKINGS
from bot.models import Booking


MOSCOW_TZ = pytz.timezone('Europe/Moscow')


def get_bookings(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id

    bookings = Booking.objects.filter(customer__telegram_id=user_id)

    text = 'У вас пока нет записей, давайте запишемся!'

    kb = InlineKeyboardMarkup()

    if bookings:
        text = ''
        for booking in bookings:
            services = ''
            for service in booking.service.all():
                services += service.name + ', '

            text += (
                f'☀️ {services} на {str(booking.date_time_start.astimezone(MOSCOW_TZ))[:-9]}\n'
                f'В {booking.room.name}\n\n'
            )

        kb.add(DELETE_BOOKINGS)

    kb.add(GO_TO_MENU)
    bot.edit_message_text(text, user_id, callback.message.message_id, reply_markup=kb)


def delete_booking_btn(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id

    text = 'Какую запись вы хотите отменить?'

    user_bookings = Booking.objects.filter(customer__telegram_id=user_id)

    kb = InlineKeyboardMarkup()

    for booking in user_bookings:
        btn = InlineKeyboardButton(
            text=str(booking.date_time_start)[5:10] + str(booking.date_time_start.astimezone(MOSCOW_TZ))[10:16],
            callback_data=f'delete-booking_{booking.pk}'
        )
        kb.add(btn)

    kb.add(GO_TO_MENU)

    bot.edit_message_text(text, user_id, callback.message.message_id, reply_markup=kb)


def delete_booking(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id

    _, booking_pk = callback.data.split('_')

    booking = Booking.objects.get(pk=booking_pk)
    booking.delete()

    text = 'Успешно отменили запись, давайте запишемся на другое время?'

    bot.edit_message_text(text, user_id, callback.message.message_id, reply_markup=GO_TO_MENU_MARKUP)

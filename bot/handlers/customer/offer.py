from datetime import datetime, date, timedelta

from django.conf import settings
from telebot.types import (
    CallbackQuery,
)

from bot.models import (
    Offer,
)
from bot import bot, logger


def change_repeat_offer_time(callback: CallbackQuery) -> None:
    _, offer_id = callback.data.split('_')

    try:
        offer = Offer.objects.get(pk=offer_id)
    except Offer.DoesNotExist:
        logger.error(f"Предложение с id {offer_id} не найдено")
        bot.answer_callback_query(callback.id, "Ошибка: предложение не найдено")
        return

    offer.date += timedelta(days=2)
    offer.save()

    try:
        bot.delete_message(callback.from_user.id, callback.message.message_id)
    except Exception as e:
        logger.error(f"Ошибка при удалении сообщения: {e}")

    bot.answer_callback_query(callback.id, "Время предложения успешно изменено")

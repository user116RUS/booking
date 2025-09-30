from functools import wraps

from telebot.types import Message

from bot import bot, logger
from django.conf import settings


def restricted(func):
    """If settings.PER_MODE == True functions will be allowed only for settings.ALLOWED_USERS. """
    @wraps(func)
    def wrapped(message: Message) -> None:
        user_id = message.chat.id
        if settings.PERMISSION_MODE and user_id not in settings.ALLOWED_USERS:
            bot.send_message(user_id, f'⛔ похоже, у вас нет доступа к этому ассистенту')
            logger.error(f'Попытка общения с ботом от {user_id}')
            return
        return func(message)

    return wrapped


"""
from datetime import timedelta
delta = timedelta(
    days=50,
    seconds=27,
    microseconds=10,
    milliseconds=29000,
    minutes=5,
    hours=8,
    weeks=2
)
# Only days, seconds, and microseconds remain
delta
datetime.timedelta(days=64, seconds=29156, microseconds=10)
"""

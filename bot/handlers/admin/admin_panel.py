from functools import wraps

import logging
from django.conf import settings
from telebot.types import (
    Message,
    CallbackQuery
)
from bot.models import Customer

from bot import bot, logger
from bot.keyboards import (
    GO_TO_MENU_MARKUP,
    MENU_MARKUP
)
from bot.texts import START_MAILING, SUCCESS

start_time = 8
end_time = 20


def admin_permission(func):
    """
    Checking user for admin permission to access the function.
    """
    @wraps(func)
    def wrapped(message: Message) -> None:
        user_id = message.from_user.id
        user = Customer.objects.get(telegram_id=user_id)
        if not user.is_admin:
            bot.send_message(user_id, '⛔ У вас нет администраторского доступа')
            logging.warning(f'Попытка доступа к админ панели от {user_id}')
            return
        return func(message)
    return wrapped


@admin_permission
def main_pipline(message: Message) -> None:
    bot.send_message(message.chat.id, "Админ панель 👾", reply_markup=MENU_MARKUP)


@admin_permission
def main_pipline_callback(call: CallbackQuery) -> None:
    response = "Меню редактирования бота"
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.id,
        text=response,
        reply_markup=MENU_MARKUP
    )


@admin_permission
def change_work_time(call: CallbackQuery) -> None:
    response = "Измените время начала и конца рабочего дня"
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.id,
        text=response,
        reply_markup=MENU_MARKUP
    )


"""Mailing"""


@admin_permission
def mailing(callback: CallbackQuery) -> None:
    bot.send_message(callback.from_user.id, START_MAILING)
    bot.register_next_step_handler(callback.message, mailing2)


@admin_permission
def mailing2(message: Message) -> None:
    msg_for_users = message.text

    customers = Customer.objects.all()

    for customer in customers:
        try:
            bot.send_message(customer.telegram_id, msg_for_users, reply_markup=GO_TO_MENU_MARKUP)
        except Exception as e:
            logger.error(f'Error from mailing2 with {customer.name}: {e}')
    bot.send_message(message.chat.id, SUCCESS)

from telebot.types import (
    CallbackQuery,

)

from bot import bot
from bot.keyboards import GO_TO_MENU_MARKUP


def get_admin_info(callback: CallbackQuery) -> None:
    chat_id = callback.message.chat.id

    bot.edit_message_text(
        'Если не нашли нужную услугу или нужно заказать запчасть, позвоните Данису: 8-000-000-0000',
        chat_id,
        callback.message.message_id,
        reply_markup=GO_TO_MENU_MARKUP
    )

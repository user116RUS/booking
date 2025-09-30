
from telebot.types import (
    Message
)

from bot import AI_ASSISTANT, bot, logger


def chat_with_ai(message: Message) -> None:
    """Chatting with AI handler.  """

    user_id = message.chat.id
    user_message = message.text

    msg = bot.send_message(message.chat.id, 'Думаю над ответом 💭')
    bot.send_chat_action(user_id, 'typing')

    try:
        response = AI_ASSISTANT.get_response(user_id, user_message)
        bot.delete_message(user_id, msg.message_id)
        bot.send_message(user_id, response)
    except Exception as e:
        AI_ASSISTANT.clear_chat_history(user_id)
        logger.error(f'Error occurred: {e}')


def clean_history(message: Message) -> None:
    """Clean AI chatting history."""
    try:
        AI_ASSISTANT.clear_chat_history(message.chat.id)
        bot.send_message(message.chat.id, 'Успешно')
    except Exception as e:
        bot.send_message(message.chat.id, 'Уже очищено')
        logger.error(e)
    return

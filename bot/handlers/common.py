from telebot.types import (
    CallbackQuery,
    Message
)

from bot import bot, texts, logger, AI_ASSISTANT
from bot.keyboards import MAIN_MARKUP, START_REGISTRATION
from bot.models import Customer
from bot.states import AiChattingStates, StartRegistrationStates
from bot.utils.general import restricted


@restricted
def start(message: Message) -> None:
    """Обработчик команды /start  """
    user_id = message.from_user.id

    try:
        user = Customer.objects.get(telegram_id=user_id)
    except Customer.DoesNotExist:
        text = 'Я ассистент для записи, Очень рад тебя видеть здесь! \nДавай познакомимся?'
        bot.send_message(chat_id=user_id, text=text, reply_markup=START_REGISTRATION)
        logger.info(f'{user_id}, started registration')
        return

    bot.set_state(user_id, AiChattingStates)
    bot.send_chat_action(user_id, "typing")

    text = 'Для записи нажмите кнопку ниже ⤵️\n\nЕсли есть вопросы, напишите в чат'

    bot.send_message(message.chat.id, text, reply_markup=MAIN_MARKUP)
    logger.info(f"User {message.chat.id}: sent /start command")


def start_callback(callback: CallbackQuery) -> None:
    """Обработчик колбэка start  """

    user_id = callback.from_user.id

    try:
        user = Customer.objects.get(telegram_id=user_id)
    except Customer.DoesNotExist:
        text = 'Я ассистент для записи, Очень рад тебя видеть здесь! \nДавай познакомимся?'
        bot.send_message(chat_id=user_id, text=text, reply_markup=START_REGISTRATION)
        logger.info(f'{user_id}, started registration')
        return

    bot.set_state(user_id, AiChattingStates)
    bot.send_chat_action(user_id, "typing")

    text = 'Для записи нажмите кнопку ниже ⤵️\n\nЕсли есть вопросы, напишите в чат'

    bot.delete_message(user_id, callback.message.id)
    bot.send_message(callback.message.chat.id, text, reply_markup=MAIN_MARKUP)
    logger.info(f"User {callback.message.chat.id}: sent /start command")


def help_(message: Message) -> None:
    """Handler command /help."""

    msg_text = texts.HELP_TEXT
    bot.send_message(message.chat.id, msg_text)

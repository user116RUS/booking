from telebot.types import (
    CallbackQuery,
    Message,
)

from bot import bot, keyboards
from bot.keyboards import MAIN_MARKUP
from bot.models import Customer
from bot.states import AiChattingStates, StartRegistrationStates
from telebot.types import ReplyKeyboardRemove


def start_registration(call: CallbackQuery) -> None:
    user_id = call.from_user.id

    bot.set_state(user_id, StartRegistrationStates.init)
    bot.reset_data(user_id)

    text = 'Напишите и отправьте свое имя:'
    msg = bot.send_message(user_id, text)

    bot.register_next_step_handler(msg, save_username)


def save_username(message: Message) -> None:
    user_id = message.from_user.id
    msg_text = message.text

    with bot.retrieve_data(user_id) as data:
        data['user_name'] = msg_text

    text = f'Приятно познакомиться {msg_text}! Теперь предоставьте ваш номер (Кнопка ниже)'

    msg = bot.send_message(user_id, text, reply_markup=keyboards.GET_PHONE_NUMS)

    bot.register_next_step_handler(msg, save_phone_number)


def save_phone_number(message: Message) -> None:
    user_id = message.from_user.id
    phone_number = message.contact.phone_number

    with bot.retrieve_data(user_id) as d:
        name = d['user_name']
    Customer.objects.update_or_create(
        telegram_id=user_id,
        name=name,
        phone_number=phone_number
    )
    bot.delete_state(user_id)
    bot.reset_data(user_id)
    bot.set_state(user_id, AiChattingStates)

    msg = bot.send_message(user_id, 'Успешно!', reply_markup=ReplyKeyboardRemove())
    bot.delete_message(user_id, msg.id, timeout=200)
    bot.send_message(user_id, 'Приятно познакомиться. Теперь могу Вас записать! Для этого нажми кнопку ниже\n\n '
                              'Или можете спросить у меня интересующий вопрос 😊', reply_markup=MAIN_MARKUP)

import datetime

from django.conf import settings
from telebot.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from bot import bot, GSheetsAPI, AI_ASSISTANT


months = [
    'Январь ❄️',
    'Февраль 🌨',
    'Март ⛅️',
    'Апрель 🌤',
    'Май ☀️',
    'Июнь 🏖',
    'Июль 🏝️',
    'Август ☀️',
    'Сентябрь 🍃',
    'Октябрь 🍂',
    'Ноябрь 🌨',
    'Декабрь 🎄'
]


def get_analytics(callback: CallbackQuery) -> None:
    chat_id = callback.message.chat.id

    now = datetime.datetime.now()
    current_month = now.month

    periods = InlineKeyboardMarkup()

    for i in range(current_month):
        button = InlineKeyboardButton(text=months[i], callback_data=f'analytics-get_{i + 1}')
        periods.add(button)

    bot.edit_message_text('Выберите месяц:', chat_id, callback.message.id, reply_markup=periods)


def get_month_analytics(callback: CallbackQuery) -> None:
    chat_id = callback.message.chat.id
    _, month = callback.data.split('_')

    bot.delete_message(chat_id, callback.message.id)

    msg = bot.send_animation(
        chat_id=chat_id,
        animation='https://cdn.dribbble.com/users/980520/screenshots/2859415/monitoring.gif',
        caption=f'Получаю данные за {month} месяц'
    )

    data = GSheetsAPI.get_all_rows_by_page_name(month)

    request = (
        f'Исходя из данных сделай глубокий бизнесс анализ, как будто ты бизнесс аналитик. Так же нужено показать '
        f'заполняемость.'
        f'Форматирование текста строго: '
        f'*bold text*'
        f'_italic text_'
        f'[text](URL)'
        f'`inline fixed-width code`'
        f'``pre-formatted fixed-width code block```'
        f'Вот порядок данных, который тебе понадобится  {data[0]}. \n'
        f'Вот список записей. Где сумма 0, значит запись отменена:\n'
        f'{data[1:]}'
    )

    response = AI_ASSISTANT.get_single_response(request)

    bot.delete_message(chat_id=chat_id, message_id=msg.id)

    try:
        bot.send_message(chat_id, response)

    except:
        bot.send_message(chat_id, response, parse_mode='')

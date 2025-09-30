from telebot.types import CallbackQuery
from bot import bot, GCalendarAPI
from bot.models import Service, Customer
from BOT_BOOK.settings import OWNER_ID


def calendar_event_create(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    _, *data = callback.data.split('_')

    service = Service.objects.get(pk=data[2])

    date_start = data[1]
    date_end = data[1]
    time_start = f'{data[3]}{data[4]}:00'

    hour_end = service.duration // 60 + int(data[3])
    minutes_end = service.duration % 60 + int(str(data[4])[1:])
    if minutes_end > 50:
        hour_end += 1
        minutes_end = minutes_end % 60
    time_end = f'{hour_end}:{minutes_end}:00'
    name_event = service.name
    event_info = service.info
    customer = Customer.objects.get(telegram_id=callback.from_user.id)

    event = {
        'summary': name_event,
        'description': event_info,
        'start': {
            'dateTime': f'{date_start}T{time_start}+03:00',
        },
        'end': {
            'dateTime': f'{date_end}T{time_end}+03:00',
        }
    }

    GCalendarAPI.create_event(event)

    bot.send_message(user_id, 'Вы успешно записались')

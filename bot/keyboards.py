from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    BotCommand,
    ReplyKeyboardRemove
)


"""InlineKeyboards"""

START_REGISTRATION = InlineKeyboardMarkup()
start_btn = InlineKeyboardButton(text='Начать', callback_data='start_registration')
START_REGISTRATION.add(start_btn)


VOICE_CHOOSE_MARKUP = InlineKeyboardMarkup(row_width=2)
MODE_CHOOSE_MARKUP = InlineKeyboardMarkup(row_width=2)

MENU_MARKUP = InlineKeyboardMarkup(row_width=2)
ANALYTICS = InlineKeyboardButton(
    text='Аналитика 💸',
    callback_data='analytics_get'
)
URL_GOOGLE_CALENDAR = InlineKeyboardButton(
    text='Календарь 🗓',
    url='https://calendar.google.com/calendar/embed?src=3966a4c61a04f7f6ca23604572956ad1f77751b051473baa85f53437c262f001%40group.calendar.google.com&ctz=Europe%2FMoscow'
)
DATA_US = InlineKeyboardButton(text='Рассылка 📨', callback_data='mailing')
URL_GOOGLE_SHEETS = InlineKeyboardButton(
    text='Таблицы 📈',
    url='https://docs.google.com/spreadsheets/d/17-3I6fPV_soUbbtolBdx0SDDiJQSKGC2dfS39J6t_lw/edit?gid=1585032929#gid=1585032929'
)
WORK_TIME_CHANGE = InlineKeyboardButton(text='Изменение времени работы', callback_data='work_time_change')
MENU_MARKUP.add(ANALYTICS).add(DATA_US).add(URL_GOOGLE_CALENDAR).add(URL_GOOGLE_SHEETS)  # .add(WORK_TIME_CHANGE)

MAIN_MARKUP = InlineKeyboardMarkup(row_width=2)
product_list = InlineKeyboardButton(text='Магазин 🛍', callback_data='product-list')
booking = InlineKeyboardButton(text='Записаться! 🔖', callback_data='booking-button')
selected_services = InlineKeyboardButton(text='Выбранные услуги 🛒', callback_data='selected-services-view_-1')
customer_bookings = InlineKeyboardButton(text='Мои записи 📌', callback_data='get-bookings')
MAIN_MARKUP.add(booking).add(selected_services).add(customer_bookings).add(product_list)

GO_TO_MENU_MARKUP = InlineKeyboardMarkup()
GO_TO_MENU = InlineKeyboardButton(text='Вернуться в меню 🔖', callback_data='go-to-menu')
GO_TO_MENU_MARKUP.add(GO_TO_MENU)

CONNECTION_WITH_ADMIN = InlineKeyboardButton(text='Другое', callback_data='admin-contact')

DELETE_BOOKINGS = InlineKeyboardButton(text='Отменить запись 🚫', callback_data='delete-bookings')


"""ReplyKeyboards"""


GET_PHONE_NUMS = ReplyKeyboardMarkup(
    one_time_keyboard=True,
    resize_keyboard=True,
)
btn = KeyboardButton(text='Предоставить номер', request_contact=True)
GET_PHONE_NUMS.add(btn)

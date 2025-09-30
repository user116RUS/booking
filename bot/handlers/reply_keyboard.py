from telebot import types

MAIN_MARKUP = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
MAIN_MARKUP.add('Бронирование')
MAIN_MARKUP.add('Настройки')

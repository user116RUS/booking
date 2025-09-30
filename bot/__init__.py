import logging
import telebot

from bot.apis.ai import GigaChatAPI, OpenAIAPI
from bot.apis.google import GoogleCalendarAPI, GoogleSheetsAPI
from django.conf import settings


commands = settings.BOT_COMMANDS

bot = telebot.TeleBot(
    settings.BOT_TOKEN,
    parse_mode='Markdown',
    threaded=False
)

bot.set_my_commands(commands)

logging.info(f'@{bot.get_me().username} started')

AI_ASSISTANT = OpenAIAPI()
GSheetsAPI = GoogleSheetsAPI(settings.SPREADSHEET_ID)
GCalendarAPI = GoogleCalendarAPI()

logger = telebot.logger
logger.setLevel(logging.INFO)

import pytz

from django.conf import settings

from django.core.management.base import BaseCommand

from bot import bot, logger

moscow_tz = pytz.timezone('Europe/Moscow')


class Command(BaseCommand):
    help = 'Command for test cron'

    def handle(self, *args: str, **options: str) -> None:
        bot.send_message(settings.OWNER_ID, 'Gh!')
        logger.info('Test cron done')

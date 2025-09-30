import pytz
from datetime import datetime, date, timedelta

from django.conf import settings
from telebot.types import (
    CallbackQuery,
)

from bot.models import (
    Customer,
    Offer,
    Service,
)
from bot import bot, logger


def create_offer_by_customer_service(customer: Customer, service: Service, date_time_start) -> None:
    if service.repeat:
        next_date = date_time_start + timedelta(
            days=service.repeat)
        Offer.objects.create(
            service=service,
            customer=customer,
            date=next_date,
        )


def delete_offer_by_customer_service(customer: Customer, service: Service) -> None:
    try:
        offers = Offer.objects.filter(service=service, customer=customer)
        for offer in offers:
            offer.delete()
        logger.info(f'deleted offer')
    except Exception as e:
        logger.error(f'can`t delete offer: {e}')

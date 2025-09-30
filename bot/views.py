from traceback import format_exc

from asgiref.sync import sync_to_async
from django.conf import settings
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from telebot.apihelper import ApiTelegramException
from telebot.types import Update


from bot import bot, logger
from bot.handlers import *
from bot.texts import HELP_TEXT
from bot.states import (
    AiChattingStates
)


@require_GET
def set_webhook(request: HttpRequest) -> JsonResponse:
    """Setting webhook."""
    bot.set_webhook(url=f"{settings.HOOK}/bot/{settings.BOT_TOKEN}")
    bot.send_message(settings.OWNER_ID, "webhook set")
    return JsonResponse({"message": "OK"}, status=200)


@require_GET
def status(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"message": "OK"}, status=200)


@csrf_exempt
@require_POST
@sync_to_async
def index(request: HttpRequest) -> JsonResponse:
    if request.META.get("CONTENT_TYPE") != "application/json":
        return JsonResponse({"message": "Bad Request"}, status=403)

    json_string = request.body.decode("utf-8")
    update = Update.de_json(json_string)
    try:
        bot.process_new_updates([update])
    except ApiTelegramException as e:
        logger.error(f"Telegram exception. {e} {format_exc()}")
    except ConnectionError as e:
        logger.error(f"Connection error. {e} {format_exc()}")
    except Exception as e:
        user_id = update.message.from_user.id if update.message else update.callback_query.from_user.id
        bot.send_message(user_id, HELP_TEXT)
        logger.error(f"Unhandled exception. {e} {format_exc()}")
    return JsonResponse({"message": "OK"}, status=200)


"""
Common
"""


start = bot.message_handler(commands=["start"])(start)
help_ = bot.message_handler(commands=["help"])(help_)

start_callback = bot.callback_query_handler(lambda c: c.data == 'go-to-menu')(start_callback)


"""
Admin
"""

get_analytics = bot.callback_query_handler(lambda c: c.data == 'analytics_get')(get_analytics)
get_month_analytics = bot.callback_query_handler(lambda c: c.data.startswith('analytics-get_'))(get_month_analytics)
mailing = bot.callback_query_handler(lambda c: c.data == 'mailing')(mailing)
main_pipline = bot.message_handler(commands=["admin"])(main_pipline)
main_pipline_callback = bot.callback_query_handler(
    lambda c: c.data == "admin_pipline")(main_pipline_callback)


"""
Apis
"""


calendar_event_create = bot.callback_query_handler(lambda c: c.data.startswith('a_book_'))(calendar_event_create)


"""
Customer
"""


chat_with_ai = bot.message_handler(
    content_types=[
        "text",
    ],
)(chat_with_ai)

start_registration = bot.callback_query_handler(
    lambda c: c.data == "start_registration")(start_registration)

clean_history = bot.message_handler(commands=['forget'])

product_list = bot.callback_query_handler(lambda c: c.data == "product-list")(product_list)

start_booking = bot.callback_query_handler(lambda c: c.data == 'booking-button')(start_booking)

selected_services_view = bot.callback_query_handler(
    lambda c: c.data.startswith('selected-services-view')
)(selected_services_view)

choose_service = bot.callback_query_handler(lambda c: c.data.startswith('view-category_'))(choose_service)

view_service = bot.callback_query_handler(lambda c: c.data.startswith('view-service_'))(view_service)

choose_room = bot.callback_query_handler(lambda c: c.data.startswith('choose-room_'))(choose_room)

show_calendar = bot.callback_query_handler(lambda c: c.data.startswith('choose-datetime_'))(show_calendar)

show_times = bot.callback_query_handler(lambda c: c.data.startswith('times-view_'))(show_times)

choose_daypart = bot.callback_query_handler(lambda c: c.data.startswith('choose-daypart_'))(choose_daypart)

delete_selected_service = bot.callback_query_handler(
    lambda c: c.data.startswith('delete-selected-service_')
)(delete_selected_service)

create_booking = bot.callback_query_handler(lambda c: c.data.startswith('book_'))(create_booking)

product_view = bot.callback_query_handler(lambda c: c.data.startswith("products_"))(product_view)

buy_product = bot.callback_query_handler(lambda c: c.data.startswith("buy-product_"))(buy_product)

buy_yes_product = bot.callback_query_handler(lambda c: c.data.startswith("buy-yes-product_"))(buy_yes_product)

choose_service = bot.callback_query_handler(lambda c: c.data.startswith('view-category_'))(choose_service)

view_service = bot.callback_query_handler(lambda c: c.data.startswith('view-service_'))(view_service)

choose_room = bot.callback_query_handler(lambda c: c.data.startswith('choose-room_'))(choose_room)

show_calendar = bot.callback_query_handler(lambda c: c.data.startswith('choose-datetime_'))(show_calendar)

get_admin_info = bot.callback_query_handler(lambda c: c.data == 'admin-contact')(get_admin_info)

get_bookings = bot.callback_query_handler(lambda c: c.data == 'get-bookings')(get_bookings)

delete_booking = bot.callback_query_handler(lambda c: c.data.startswith('delete-booking_'))(delete_booking)

delete_booking_btn = bot.callback_query_handler(lambda c: c.data == 'delete-bookings')(delete_booking_btn)

#choose_service = bot.callback_query_handler(lambda c: c.data.startswith('change_'))(choose_service)

change_repeat_offer_time = bot.callback_query_handler(
    lambda c: c.data.startswith('remind-later_')
)(change_repeat_offer_time)

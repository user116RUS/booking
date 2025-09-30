from .admin.admin_panel import main_pipline, main_pipline_callback, mailing
from .admin.analytics import get_analytics, get_month_analytics

from .common import (
    help_,
    start,
    start_callback
)

from .customer.ai import chat_with_ai, clean_history

from .customer.booking_crud import get_bookings, delete_booking_btn, delete_booking

from .customer.registration import start_registration

from .customer.shop import product_list, product_view, buy_product, buy_yes_product

from .customer.booking import (
    show_times,
    choose_daypart,
    choose_room,
    choose_service,
    choose_service,
    delete_selected_service,
    selected_services_view,
    start_booking,
    show_calendar,
    create_booking,
    view_service
)

from .customer.calendar import calendar_event_create

from .customer.get_admin import get_admin_info

from .customer.offer import change_repeat_offer_time


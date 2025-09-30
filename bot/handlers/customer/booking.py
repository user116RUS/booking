import calendar
import pytz
from datetime import datetime, date, timedelta

from django.conf import settings
from telebot.types import (
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)

from bot import bot, GCalendarAPI, GSheetsAPI, logger
from bot.keyboards import CONNECTION_WITH_ADMIN, GO_TO_MENU, MAIN_MARKUP
from bot.models import (
    Booking,
    Customer,
    Offer,
    Service,
    Room,
    ServiceCategory
)
from BOT_BOOK.settings import OWNER_ID
from bot.states import BookingStates
from bot.utils import offers


ENTER_FROM_MENU_MARKER: int = -1
MOSCOW_TZ = pytz.timezone('Europe/Moscow')


def start_booking(callback: CallbackQuery) -> None:
    user_id = callback.message.from_user.id
    chat_id = callback.message.chat.id

    bot.set_state(user_id, BookingStates.init)
    bot.retrieve_data(user_id, chat_id)

    categories = ServiceCategory.objects.all()

    categories_kb = InlineKeyboardMarkup()

    info_text = 'Выберите категорию:'

    for category in categories:
        categories_btn = InlineKeyboardButton(
            text=category.name,
            callback_data=f'view-category_{category.pk}_{0}'
        )
        categories_kb.add(categories_btn)

    categories_kb.add(GO_TO_MENU)

    bot.delete_message(chat_id, callback.message.id)

    bot.send_message(
        text=info_text,
        chat_id=chat_id,
        reply_markup=categories_kb
    )


def choose_service(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    _, category_pk, services_list_id = callback.data.split('_')  # Получаем айди категории и номер списка услуг (для пагинации)(базово - 0)
    services_list_id = int(services_list_id)

    services = Service.objects.filter(category__pk=category_pk,).order_by("name")  # Фильтруем по алфавиту все услуги
    services_kb = InlineKeyboardMarkup()
    services_btns = list()

    for service in services:
        service_btn = InlineKeyboardButton(text=service.name, callback_data=f'view-service_{service.pk}_{services_list_id}')
        services_btns.append(service_btn)
        #services_kb.add(service_btn)

    # Сделать обработку случая, если список пуст
    services_buttns = [services_btns[i:i + 4] for i in range(0, len(services), 5)]  # Распределяем все услуги в списки по 5
    if services_list_id > len(services_buttns):  # Обработка случая, если при нажатии Следующая страница айди становится больше длины списка // Отправляем юзера на первый списоак( в начало списка )
        services_list_id = 0
    for service in services_buttns[services_list_id-1]:  # Добавляем кнопки в клавиатуру
        services_kb.add(service)

    services_kb.add(CONNECTION_WITH_ADMIN)
    services_kb.add(InlineKeyboardButton(text="Следующая страница >", callback_data=f'view-category_{category_pk}_{services_list_id+1}'))
    #services.kb.add(
     #   InlineKeyboardButton(text="Предыдущая страница <", callback_data=f"change_{category_pk}_{services_list_id - 1}"))

    services_kb.add(InlineKeyboardButton(text='⬅️ назад', callback_data=f'booking-button'))

    bot.edit_message_text(
        text='Выберите услугу:',
        chat_id=user_id,
        message_id=callback.message.id,
        reply_markup=services_kb
    )


def view_service(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    _, service_pk, services_list_id = callback.data.split('_')
    services_list_id = int(services_list_id)

    service = Service.objects.get(pk=service_pk)

    text = (f'*{service.name}*\n{service.info}\n\n🫰Цена *от*: _{service.price}_ руб.\n\n'
            f'⌛Примерное время: {service.duration} минут.'
            f'\n\n_Внимание! Цена и время могут изменяться, не является публичной офертой_')

    keyboard = InlineKeyboardMarkup()
    back_btn = InlineKeyboardButton(text='⬅️ назад', callback_data=f'view-category_{service.category.pk}_{services_list_id}')

    choose_date_time_btn = InlineKeyboardButton(
        text='Выбрать!', callback_data=f'selected-services-view_{service_pk}'
    )
    keyboard.add(choose_date_time_btn).add(back_btn)
    bot.edit_message_text(
        text=text,
        chat_id=user_id,
        message_id=callback.message.id,
        reply_markup=keyboard
    )


def selected_services_view(callback: CallbackQuery) -> None:
    chat_id = callback.message.chat.id

    _, service_pk = callback.data.split('_')

    customer = Customer.objects.get(telegram_id=chat_id)

    if int(service_pk) != ENTER_FROM_MENU_MARKER:
        customer.order.add(Service.objects.get(pk=service_pk))

    keyboard = InlineKeyboardMarkup(row_width=2)
    text = 'У вас нет выбранных услуг, давайте добавим:'

    if len(customer.order.all()) != 0:
        booking_button = InlineKeyboardButton(text='Выбрать дату и время ⏩', callback_data=f'choose-room_{service_pk}')
        keyboard.add(booking_button)
        text = 'Ваши услуги: \n (вы уже можете записаться на удобное время, или добавить еще услуги)'

    add_service = InlineKeyboardButton(text='Добавить услугу ➕', callback_data='booking-button')

    for service in customer.order.all():
        btn = InlineKeyboardButton(text=service.name, callback_data=f'view-service_{service.pk}')
        del_service = InlineKeyboardButton(text='❌', callback_data=f'delete-selected-service_{service.pk}')
        keyboard.add(btn, del_service)

    keyboard.add(add_service, GO_TO_MENU)

    bot.edit_message_text(
        text=text,
        chat_id=chat_id,
        message_id=callback.message.message_id,
        reply_markup=keyboard
    )


def delete_selected_service(callback: CallbackQuery) -> None:
    chat_id = callback.from_user.id

    _, service_pk = callback.data.split('_')

    try:
        customer = Customer.objects.get(telegram_id=chat_id)
        service = Service.objects.get(pk=service_pk)
        customer.order.remove(service)

        keyboard = InlineKeyboardMarkup(row_width=2)
        text = 'У вас нет выбранных услуг, давайте добавим:'

        if customer.order.all():
            booking_button = InlineKeyboardButton(text='Выбрать дату и время ⏩',
                                                  callback_data=f'choose-room_{service_pk}')
            keyboard.add(booking_button)
            text = 'Ваши услуги: \n (вы уже можете записаться на удобное время, или добавить еще услуги)'

        add_service = InlineKeyboardButton(text='Добавить услугу ➕', callback_data='booking-button')

        for service in customer.order.all():
            btn = InlineKeyboardButton(text=service.name, callback_data=f'view-service_{service.pk}')
            del_service = InlineKeyboardButton(text='❌', callback_data=f'delete-selected-service_{service.pk}')
            keyboard.add(btn, del_service)

        keyboard.add(add_service, GO_TO_MENU)

        bot.edit_message_text(
            text=text,
            chat_id=chat_id,
            message_id=callback.message.message_id,
            reply_markup=keyboard
        )
    except Exception as e:
        logger.error(f'{e}. \nfunc: {delete_selected_service.__name__}')


def choose_room(callback: CallbackQuery) -> None:
    """Choosing room or location if more than one."""
    user_id = callback.from_user.id
    _, service_pk = callback.data.split('_')

    rooms = Room.objects.all()

    text = 'Куда запишемся?\n' + '\n\n'.join([f'{room}\n{room.info}' for room in rooms])

    keyboard = InlineKeyboardMarkup()
    back_btn = InlineKeyboardButton(text='⬅️ назад', callback_data=f'view-service_{service_pk}')

    for room in rooms:
        btn = InlineKeyboardButton(text=room.name, callback_data=f'choose-datetime_{service_pk}_{room.pk}')
        keyboard.add(btn)
    keyboard.add(back_btn)

    bot.edit_message_text(
        text=text,
        chat_id=user_id,
        message_id=callback.message.id,
        reply_markup=keyboard
    )


def show_calendar(callback: CallbackQuery, year=None, month=None):
    _, service_pk, room_pk = callback.data.split('_')

    now = MOSCOW_TZ.localize(datetime.now())

    if year is None:
        year = now.year
    if month is None:
        month = now.month

    markup = InlineKeyboardMarkup()

    _, num_days = calendar.monthrange(year, month)
    month_names = [
        "",
        "Январь",
        "Февраль",
        "Март",
        "Апрель",
        "Май",
        "Июнь",
        "Июль",
        "Август",
        "Сентябрь",
        "Октябрь",
        "Ноябрь",
        "Декабрь"
    ]
    month_name = month_names[month]

    markup.add(InlineKeyboardButton(month_name, callback_data="None"))

    week_days = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    markup.row(*(InlineKeyboardButton(day, callback_data="None") for day in week_days))  # Добавляем дни недели

    week = []
    first_day_weekday = date(year, month, 1).weekday()
    week.extend([InlineKeyboardButton(" ", callback_data="None")] * first_day_weekday)

    for day in range(1, num_days + 1):
        datef = date(year, month, day)
        if datef < now.date():  # Добавляем пустую кнопку для дней до сегодняшнего дня
            week.append(InlineKeyboardButton(" ", callback_data="None"))
            first_day_weekday = (first_day_weekday + 1) % 7
            if first_day_weekday == 0 and week:  # Если неделя закончилась, добавляем ее в календарь
                markup.row(*week)
                week = []
            continue
        date_str = datef.strftime("%Y-%m-%d")
        week.append(InlineKeyboardButton(str(day), callback_data=f"choose-daypart_{room_pk}_{date_str}"))

        if len(week) == 7:  # Если набралась полная неделя, добавляем ее в календарь
            markup.row(*week)
            week = []

    # Добавляем оставшиеся дни
    if week:
        markup.row(*week)

    # Добавляем кнопки для пагинации месяцев
    if month == 1:
        prev_month = 12
        prev_year = year - 1
    else:
        prev_month = month - 1
        prev_year = year

    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    markup.row(
        InlineKeyboardButton("<", callback_data=f"prev-{prev_year}-{prev_month + 1}*_{service_pk}_{room_pk}"),
        InlineKeyboardButton(">", callback_data=f"next-{next_year}-{next_month - 1}*_{service_pk}_{room_pk}"),
    )
    markup.add(GO_TO_MENU)
    try:
        bot.edit_message_text(
            "Выберите удобную для вас дату:",
            callback.message.chat.id,
            callback.message.id,
            reply_markup=markup
        )
    except:
        bot.send_message(callback.message.chat.id, "Выберите удобную для вас дату:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: str(call.data).startswith("prev") or str(call.data).startswith("next"))
def change_calendar(call):
    month_year_str_tail, _ = call.data.split("*")

    marker, year, month = month_year_str_tail.split("-")

    year = int(year)
    month = int(month)

    if marker == "prev":
        month -= 1
        if month < 1:
            month = 12
            year -= 1
    else:
        month += 1
        if month > 12:
            month = 1
            year += 1
    show_calendar(call, year, month)


def choose_daypart(callback: CallbackQuery) -> None:
    user_id = callback.message.chat.id
    _, room_pk, selected_date = callback.data.split('_')

    try:
        room = Room.objects.get(pk=room_pk)
        calendar_id = room.calendar_id
        events = GCalendarAPI.get_day_events(calendar_id, selected_date)

        moscow_tz = pytz.timezone(settings.TIME_ZONE)

        # Проверка наличия записей с названием "через бот"
        for event in events:
            if 'через бот' not in event.get('summary', ''):
                # Преобразование времени в часовой пояс Москвы
                start_time = datetime.strptime(event['start']['dateTime'], '%Y-%m-%dT%H:%M:%S%z').astimezone(moscow_tz)
                end_time = datetime.strptime(event['end']['dateTime'], '%Y-%m-%dT%H:%M:%S%z').astimezone(moscow_tz)

                # Создание объекта Booking с дефолтными значениями кроме даты и времени
                booking = Booking.objects.create(
                    date_time_start=start_time,
                    date_time_end=end_time,
                    room=room
                )
                booking.save()

    except Exception as e:
        logger.error(e)

    kb = InlineKeyboardMarkup()
    first_part = InlineKeyboardButton(text='🌅 Первая половина дня',
                                      callback_data=f'times-view_{room_pk}_{selected_date}_first')
    second_part = InlineKeyboardButton(text='🌆 Вторая половина дня',
                                       callback_data=f'times-view_{room_pk}_{selected_date}_second')
    kb.add(first_part, second_part)

    try:
        bot.edit_message_text(
            "Выберете когда вам удобнее:",
            user_id,
            callback.message.id,
            reply_markup=kb
        )
    except:
        bot.send_message(user_id, 'Выберете когда вам удобнее:', reply_markup=kb)


def show_times(callback: CallbackQuery) -> None:
    _, room_pk, selected_date, daytime = callback.data.split('_')

    customer = Customer.objects.get(telegram_id=callback.message.chat.id)
    selected_services = customer.order.all()
    selected_room = Room.objects.get(pk=room_pk)
    date = datetime.strptime(selected_date, '%Y-%m-%d').date()

    if daytime == 'first':
        start_hour = 8
        end_hour = 12
    else:
        start_hour = 13
        end_hour = 19

    total_duration = sum(service.duration for service in selected_services)

    keyboard = []

    # Добавляем кнопки с часами
    hour_row = [InlineKeyboardButton(str(hour), callback_data='none') for hour in range(start_hour, end_hour + 1)]
    keyboard.append(hour_row)

    # Добавляем кнопки с минутами
    for minute in range(0, 60, 10):
        row = []
        for hour in range(start_hour, end_hour + 1):
            time = datetime(date.year, date.month, date.day, hour, minute)
            overlapping_bookings = Booking.objects.filter(
                date_time_start__lte=time + timedelta(minutes=total_duration),
                date_time_end__gte=time,
                room=selected_room
            )

            if not overlapping_bookings.exists():
                button = InlineKeyboardButton(
                    f"{time.strftime('%H:%M')}",
                    callback_data=f"book_{room_pk}_{selected_date}_{time.strftime('%H:%M')}"
                )
            else:
                button = InlineKeyboardButton(" ", callback_data='none')

            row.append(button)

        keyboard.append(row)

    reply_markup = InlineKeyboardMarkup(keyboard)
    reply_markup.add(GO_TO_MENU)

    try:
        bot.edit_message_text(
            f"Выберите время для записи на {selected_date} ({daytime}):",
            callback.message.chat.id,
            callback.message.id,
            reply_markup=reply_markup
        )
    except:
        bot.send_message(
            callback.message.chat.id,
            f"Выберите время для записи на {selected_date} ({daytime}):",
            reply_markup=reply_markup
        )


def create_booking(callback: CallbackQuery) -> None:
    _, room_pk, selected_date, selected_time = callback.data.split('_')

    try:

        msg = bot.edit_message_text('Записываю ... 📝', callback.from_user.id, callback.message.id,)
        bot.send_chat_action(callback.from_user.id, 'typing')

        customer = Customer.objects.get(telegram_id=callback.message.chat.id)
        selected_services = customer.order.all()
        selected_room = Room.objects.get(pk=room_pk)
        date_time_start = datetime.strptime(f"{selected_date} {selected_time}", '%Y-%m-%d %H:%M')
        total_duration = sum(service.duration for service in selected_services)
        date_time_end = date_time_start + timedelta(minutes=total_duration)

        date_time_start = MOSCOW_TZ.localize(date_time_start)
        date_time_end = MOSCOW_TZ.localize(date_time_end)

        total_sum = sum(service.price for service in selected_services)

        booking = Booking.objects.create(
            customer=customer,
            room=selected_room,
            date_time_start=date_time_start,
            date_time_end=date_time_end
        )

        booking.service.set(selected_services)

        calendar_id = selected_room.calendar_id

        selected_service_str = ""

        for selected_service in selected_services:
            selected_service_str += selected_service.name + ', '
            customer.order.remove(selected_service)

            offers.delete_offer_by_customer_service(customer, selected_service)
            offers.create_offer_by_customer_service(customer, selected_service, date_time_start)

        GCalendarAPI.create_event(
            calendar_id=calendar_id,
            summary=
            f'Запись у {customer.name}\n{selected_service_str}, Номер телефона: {customer.phone_number} через бот',
            start_datetime=date_time_start,
            end_datetime=date_time_end,
        )

        GSheetsAPI.append_row(data=[
            customer.name, selected_service_str, selected_room.name,
            str(date_time_start)[:16], str(total_duration), str(total_sum),
            str(booking.pk)
        ]
        )

        bot.send_message(OWNER_ID, f'**ПОСТУПИЛА НОВАЯ ЗАПИСЬ** \n \n'
                                   f' Пользователь {customer.name} \n'
                                   f' Записался на услуг(у/и): {selected_service_str} \n'
                                   f' Номер телефона: {customer.phone_number} \n')

        bot.edit_message_text(
            f"Запись успешно создана на {selected_date} в {selected_time}.",
            callback.message.chat.id,
            msg.id,
            reply_markup=MAIN_MARKUP
        )

    except Exception as e:
        logger.error(e)

from django.conf import settings
from telebot.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from bot import bot
from bot.keyboards import GO_TO_MENU, GO_TO_MENU_MARKUP
from bot.models import Goods, Customer


def product_list(callback: CallbackQuery) -> None:
    products = Goods.objects.all()
    kb = InlineKeyboardMarkup()

    for product in products:
        product_btn = InlineKeyboardButton(text=product.name, callback_data=f'products_{product.pk}')
        kb.add(product_btn)

    kb.add(GO_TO_MENU)

    try:
        bot.edit_message_text(
            'Магазин 🛍\nВыберите товар:',
            callback.message.chat.id,
            callback.message.id,
            reply_markup=kb
        )
    except:
        bot.delete_message(callback.message.chat.id, callback.message.id)
        bot.send_message(callback.message.chat.id, 'Магазин 🛍\nВыберите товар:', reply_markup=kb)


def product_view(callback: CallbackQuery):
    user_id = callback.from_user.id

    _, product_pk = callback.data.split('_')
    product = Goods.objects.get(pk=product_pk)
    text = f'Наименование: *{product.name}*\nОписание: {product.info}\nСтоимость: _{product.price}_ р.'
    photo = product.photo
    back_and_buy_kb = InlineKeyboardMarkup()
    buy_btn = InlineKeyboardButton(text='Купить 💳', callback_data=f'buy-product_{product.pk}')
    back_btn = InlineKeyboardButton(text='Назад ⬅️', callback_data='product-list')
    back_and_buy_kb.add(buy_btn).add(back_btn).add(GO_TO_MENU)
    bot.delete_message(user_id, callback.message.id)
    bot.send_photo(user_id, photo, caption=text, reply_markup=back_and_buy_kb)


def buy_product(callback: CallbackQuery):
    _, product_pk = callback.data.split('_')
    kb_buy = InlineKeyboardMarkup()
    buy_yes_btn = InlineKeyboardButton(text='Да ✅', callback_data=f'buy-yes-product_{product_pk}')
    buy_no_btn = InlineKeyboardButton(text='Нет ❌', callback_data='back_choice_product')
    kb_buy.add(buy_yes_btn).add(buy_no_btn).add(GO_TO_MENU)
    bot.delete_message(callback.from_user.id, callback.message.id)
    bot.send_message(callback.from_user.id, 'Зарезервировать для вас этот товар?', reply_markup=kb_buy)


def buy_yes_product(callback: CallbackQuery):
    _, product_pk = callback.data.split('_')
    product = Goods.objects.get(pk=product_pk)
    customer = Customer.objects.get(telegram_id=callback.from_user.id)
    bot.edit_message_text(
        'Успешно✅\nЗарезервировали товар, заберите у нас.',
        callback.message.chat.id,
        callback.message.id,
        reply_markup=GO_TO_MENU_MARKUP
    )
    bot.send_message(
        settings.OWNER_ID,
        f'**ПОСТУПИЛ НОВЫЙ ЗАКАЗ** \n '
        f'\nПользователь {customer.name} \nЗаказал товар: {product.name} \nИнфо: {product.info} '
        f'\nНомер заказщика: {customer.phone_number}**'
    )

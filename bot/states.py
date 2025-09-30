from telebot.handler_backends import State, StatesGroup


class AiChattingStates(StatesGroup):
    init = State()


class StartRegistrationStates(StatesGroup):
    init = State()
    name = State()


class BookingStates(StatesGroup):
    init = State

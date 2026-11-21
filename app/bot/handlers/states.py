from aiogram.fsm.state import StatesGroup, State


class Registration(StatesGroup):
    language_choice = State()
    main_menu = State()
    waiting = State()
    active_chat = State()
    interests = State()
    choose_interests = State()
    settings = State()
    choose_settings = State()


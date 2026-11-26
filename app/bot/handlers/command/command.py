from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlmodel.ext.asyncio.session import AsyncSession

from app.bot.keyboards.reply_keyboards import langs_buttons
from app.bot.handlers.states import Registration
from app.bot.handlers.registration.utils import process_search, process_active_chat
from app.core.locales import Translator
from app.core.services.user import create_user
from app.database.models import User
from app.bot.handlers.utils import show_main_menu
from app.services.queue import queue_manager


router = Router()


@router.message(CommandStart())
async def start(message: Message, state: FSMContext,
                session: AsyncSession, user: User, i18n: Translator):
    if not user:
        user = create_user(message.from_user)
        session.add(user)
        await message.answer(
            i18n.get("start.welcome"),
            reply_markup=langs_buttons()
        )
        await state.set_state(Registration.language_choice)
        return
    await show_main_menu(message, state, user, i18n)


@router.message(Command("next"))
async def process_next(message: Message, state: FSMContext,
                       user: User, i18n: Translator):
    msg_text = message.text

    current_state = await state.get_state()
    if current_state == Registration.main_menu:
        await process_search(message, state, user, i18n)
    else:
        is_active_user = await queue_manager.is_user_active(user.telegram_id)
        if is_active_user:
            await process_active_chat(message, state, user, i18n)


@router.message(Command("stop"))
async def process_stop(message: Message, state: FSMContext,
                       user: User, i18n: Translator):
    current_state = await state.get_state()
    if current_state == Registration.waiting:
        await show_main_menu(message, state, user, i18n)
    is_active_user = await queue_manager.is_user_active(user.telegram_id)
    if is_active_user:
        await process_active_chat(message, state, user, i18n)


@router.message(Command("set"))
async def process_set(message: Message, state: FSMContext,
                      user: User, i18n: Translator):
    msg_text = message.text



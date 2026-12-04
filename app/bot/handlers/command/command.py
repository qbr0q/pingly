from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlmodel.ext.asyncio.session import AsyncSession

from app.bot.keyboards.reply_keyboards import langs_buttons
from app.bot.handlers.states import Registration
from app.core.locales import Translator
from app.core.repositories import user_repository
from app.core.services.queue import queue_service
from app.database.models import User
from app.bot.handlers.utils import show_main_menu


router = Router()


@router.message(CommandStart())
async def start(message: Message, state: FSMContext,
                session: AsyncSession, user: User, i18n: Translator):
    if not user:
        user = user_repository.create_user(message.from_user)
        session.add(user)
        await message.answer(
            i18n.get("messages.welcome"),
            reply_markup=langs_buttons()
        )
        await state.set_state(Registration.language_choice)
        return
    else:
        current_state = await state.get_state()
        if current_state == Registration.active_chat:
            await message.answer(
                i18n.get("messages.in_active_chat")
            )
            return
    await show_main_menu(message, state, user, i18n)


@router.message(Command("next"), Registration.main_menu)
async def process_next(message: Message, state: FSMContext,
                       user: User, i18n: Translator):
    msg_text = message.text

    await queue_service.process_search(message, state, user, i18n)


@router.message(Command("stop"), Registration.waiting)
async def process_stop(message: Message, state: FSMContext,
                       user: User, i18n: Translator):
    await show_main_menu(message, state, user, i18n)


@router.message(Command("info"))
async def process_info(message: Message, i18n: Translator):
    await message.answer(
        i18n.get("messages.info")
    )


@router.message(Command("set"))
async def process_set(message: Message, state: FSMContext,
                      user: User, i18n: Translator):
    msg_text = message.text



from aiogram import Router
from aiogram.types import Message
from aiogram.fsm.context import FSMContext


router = Router()


@router.message()
async def message_process(message: Message, state: FSMContext):
    print()

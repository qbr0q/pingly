from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.redis import RedisStorage

from app.bot.handlers import routers
from app.core import config, settings
from app.core.utils import DataTransfer
from app.core.middlewares import *
from app.core.logger import setup_logging
from app.database import SessionLocal
from app.proxy import ProxyClient


def include_routers(dp):
    for router in routers:
        dp.include_router(router)


def include_middleware(dp):
    dp.update.middleware(DbSessionMiddleware(session_pool=SessionLocal))
    dp.update.middleware(UserRegistrationMiddleware())
    dp.update.middleware(TranslateMiddleware())
    dp.update.middleware(TermsMiddleware())
    dp.errors.outer_middleware(ErrorLoggingMiddleware())


async def setup_app():
    if settings.use_proxy:
        proxy_client = ProxyClient()
        session = proxy_client.session
    else:
        session = AiohttpSession()

    bot = Bot(
        token=config.private.bot_token,
        session=session
    )
    storage = RedisStorage.from_url(config.redis.url)
    dp = Dispatcher(storage=storage)

    include_routers(dp)
    include_middleware(dp)
    setup_logging()

    return DataTransfer(
        bot=bot,
        dp=dp
    )


async def start_app():
    components = await setup_app()

    dp = components.dp
    bot = components.bot

    await dp.start_polling(
        bot
    )

from aiogram import Bot

from app.core import config
from app.proxy import ProxyClient


proxy_client = ProxyClient()
bot = Bot(token=config.private.bot_token, session=proxy_client.session)

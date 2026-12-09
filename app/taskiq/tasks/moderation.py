from taskiq import TaskiqDepends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.services.moderation import moderation_service
from app.core import settings
from app.database.utils import get_session_dependency
from app.taskiq.broker import broker
from app.taskiq.bot import bot


@broker.task(schedule=[{"interval": settings.tasks.moderation_schedule}])
async def process_pending_reports(
    session: AsyncSession = TaskiqDepends(get_session_dependency)
):
    await moderation_service.process_pending_reports(
        session, bot
    )

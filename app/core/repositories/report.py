from sqlmodel import select

from app.core.shemas.match import MatchResultDTO
from app.core.shemas.report import ReportSaveDTO
from app.database.models.room import ChatRoom, RoomParticipant
from app.database.models.report import Report
from .base import BaseRepository


class ReportRepository(BaseRepository):
    @staticmethod
    async def get_participant_id(session, report_data: ReportSaveDTO):
        statement = select(RoomParticipant).where(
            RoomParticipant.room_id == report_data.room_id,
            RoomParticipant.telegram_id != report_data.reporter_id
        )
        result = await session.exec(statement)
        reported_data = result.one_or_none()
        return reported_data.telegram_id if reported_data else None

    @staticmethod
    async def create_report(session, report_data: ReportSaveDTO):
        new_report = Report(
            **report_data.model_dump()
        )
        session.add(new_report)


report_repo = ReportRepository()

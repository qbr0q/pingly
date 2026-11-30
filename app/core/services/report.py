from sqlmodel import select

from app.core.services.base import BaseService
from app.core.shemas.report import ReportSaveDTO
from app.database.models.room import RoomParticipant
from app.database.models.report import Report
from app.core.repositories.report import report_repo


class ReportService(BaseService):
    def __init__(self):
        super().__init__()
        self.report_repo = report_repo

    async def save_report(self, report_data: ReportSaveDTO):
        async with self.local_session() as session:
            participant_id = await self.report_repo.get_participant_id(
                session, report_data
            )
            report_data.reported_id = participant_id
            await self.report_repo.create_report(session, report_data)


report_service = ReportService()

from app.core.services.moderation import moderation_service
from app.core.shemas.report import ReportSaveDTO


def get_reason_mapper(i18n):
    reason_buttons = i18n.get("buttons.report", only_title=True)
    return reason_buttons


async def send_report(room_id, user_id, reason_code):
    report_data = ReportSaveDTO(
        room_id=room_id,
        reporter_id=user_id,
        reason_code=reason_code
    )
    await moderation_service.save_report(report_data)

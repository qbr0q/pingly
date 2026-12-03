from datetime import timedelta

from app.core.locales import i18n
from app.core.shemas.report import RestrictionMessageDTO
from app.services.user import user_client
from .mapper import REPORT_RESTRICTIONS


def get_restriction_duration(
    unique_reporters: int,
) -> timedelta | None:
    duration = None

    for threshold, restriction_duration in sorted(
        REPORT_RESTRICTIONS.items()
    ):
        if unique_reporters >= threshold:
            duration = restriction_duration

    return duration


async def send_restriction_message(
    message_data: RestrictionMessageDTO
):
    lang = await user_client.get_user_preference(
        message_data.user_id,
        "interface_language"
    )

    reason = i18n.get(
        f"buttons.report.{message_data.reason_code}.title",
        lang=lang,
    )
    expires_at_str = message_data.expires_at.strftime("%d.%m.%Y %H:%M")
    await message_data.bot.send_message(
        chat_id=message_data.user_id,
        text=i18n.get(
            f"messages.restriction.{message_data.message_type}",
            reason=reason,
            expires_at=expires_at_str,
            lang=lang
        )
    )

from datetime import timedelta

from app.core.locales import i18n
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


async def send_restriction_message(bot, user_id, expires_at, reason_code):
    lang = await user_client.get_user_preference(
        user_id,
        "interface_language",
    )

    reason = i18n.get(
        f"buttons.report.{reason_code}.title",
        lang=lang,
    )
    expires_at_str = expires_at.strftime("%d.%m.%Y %H:%M")
    await bot.send_message(
        chat_id=user_id,
        text=i18n.get(
            "messages.restriction.received",
            reason=reason,
            expires_at=expires_at_str,
            lang=lang
        )
    )

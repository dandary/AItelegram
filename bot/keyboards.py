from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.config import COMPANY_PHONE, COMPANY_SITE


def contact_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📞 Позвонить",
                    url=f"tel:{COMPANY_PHONE.replace(' ', '')}",
                ),
                InlineKeyboardButton(text="🌐 Сайт", url=COMPANY_SITE),
            ],
        ]
    )

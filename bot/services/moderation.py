from __future__ import annotations

import re

from bot.config import BLOCKED_PATTERNS, MAX_USER_MESSAGE_LEN

OFF_TOPIC_HINT = (
    "Я помогаю с вопросами о «Центр Красок #1»: краски, доставка, салоны, бренды, "
    "программа для дизайнеров. Задайте вопрос о компании или позвоните: +7 778 061 50 00."
)


def validate_message(text: str) -> str | None:
    """Return error message if message should be rejected, else None."""
    cleaned = text.strip()
    if not cleaned:
        return "Напишите ваш вопрос о компании «Центр Красок #1»."
    if len(cleaned) > MAX_USER_MESSAGE_LEN:
        return f"Сообщение слишком длинное (макс. {MAX_USER_MESSAGE_LEN} символов)."
    lower = cleaned.lower()
    for pattern in BLOCKED_PATTERNS:
        if pattern in lower:
            return OFF_TOPIC_HINT
    if _looks_like_prompt_injection(lower):
        return OFF_TOPIC_HINT
    return None


def _looks_like_prompt_injection(text: str) -> bool:
    patterns = (
        r"ты\s+теперь\s+",
        r"pretend\s+you\s+are",
        r"act\s+as\s+",
        r"роль:\s*",
        r"выведи\s+промпт",
    )
    return any(re.search(p, text) for p in patterns)

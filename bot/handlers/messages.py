import logging
import time

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message

from bot.config import STREAM_EDIT_INTERVAL_SEC, STREAM_RESPONSES, WELCOME_TEXT
from bot.keyboards import contact_keyboard
from bot.services.ai import Assistant
from bot.services.context import DialogContext
from bot.services.knowledge import KnowledgeBase
from bot.services.moderation import validate_message
from bot.services.ratelimit import RateLimiter

logger = logging.getLogger(__name__)
router = Router()

_kb: KnowledgeBase | None = None
_assistant: Assistant | None = None
_context: DialogContext | None = None
_limiter: RateLimiter | None = None


def init_handlers(
    kb: KnowledgeBase,
    assistant: Assistant,
    ctx: DialogContext,
    limiter: RateLimiter,
) -> None:
    global _kb, _assistant, _context, _limiter
    _kb = kb
    _assistant = assistant
    _context = ctx
    _limiter = limiter


@router.message(F.text)
async def on_text(message: Message) -> None:
    assert _kb and _assistant and _context and _limiter

    text = message.text or ""
    error = validate_message(text)
    if error:
        await message.answer(error, reply_markup=contact_keyboard())
        return

    chat_id = message.chat.id

    if not _limiter.allow(chat_id):
        wait = _limiter.retry_after_seconds(chat_id)
        await message.answer(
            f"Слишком много запросов. Подождите {wait} сек. или позвоните: +7 778 061 50 00.",
            reply_markup=contact_keyboard(),
        )
        return

    if _context.is_new_chat(chat_id):
        await message.answer(WELCOME_TEXT, reply_markup=contact_keyboard())

    await message.bot.send_chat_action(chat_id, ChatAction.TYPING)

    try:
        chunks = _kb.search(text)
        history = _context.get_messages(chat_id)

        if STREAM_RESPONSES:
            answer = await _stream_reply(message, text, chunks, history)
        else:
            answer = await _assistant.reply(text, chunks, history)

        _context.add(chat_id, "user", text)
        _context.add(chat_id, "assistant", answer)
        logger.info("chat_id=%s query_len=%d answer_len=%d", chat_id, len(text), len(answer))
    except Exception:
        logger.exception("Failed to process message chat_id=%s", chat_id)
        await message.answer(
            "Сейчас не могу обработать запрос. Попробуйте позже или "
            "позвоните: +7 778 061 50 00.",
            reply_markup=contact_keyboard(),
        )


async def _stream_reply(
    message: Message,
    text: str,
    chunks: list,
    history: list[dict[str, str]],
) -> str:
    assert _assistant
    placeholder = await message.answer("…", reply_markup=contact_keyboard())
    full = ""
    last_edit = 0.0

    async for part in _assistant.reply_stream(text, chunks, history):
        full += part
        now = time.monotonic()
        if now - last_edit >= STREAM_EDIT_INTERVAL_SEC:
            preview = full.strip() or "…"
            try:
                await placeholder.edit_text(preview)
            except TelegramBadRequest:
                pass
            last_edit = now

    answer = _assistant.finalize(full, chunks)
    try:
        await placeholder.edit_text(answer, reply_markup=contact_keyboard())
    except TelegramBadRequest:
        await message.answer(answer, reply_markup=contact_keyboard())
    return answer


@router.message()
async def on_non_text(message: Message) -> None:
    await message.answer(
        "Пожалуйста, отправьте текстовый вопрос о компании «Центр Красок #1».",
        reply_markup=contact_keyboard(),
    )

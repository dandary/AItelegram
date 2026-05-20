import asyncio
import logging
import re
import sys

from aiogram import Bot, Dispatcher

from bot.config import BOT_TOKEN, CEREBRAS_API_KEY, STREAM_RESPONSES
from bot.handlers import messages
from bot.services.ai import Assistant
from bot.services.context import DialogContext
from bot.services.knowledge import KnowledgeBase
from bot.services.ratelimit import RateLimiter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


class _RedactSecretsFilter(logging.Filter):
    _token_pattern = re.compile(r"\d{8,}:[A-Za-z0-9_-]{20,}")

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = self._token_pattern.sub("[REDACTED_TOKEN]", record.msg)
        return True


def _check_config() -> None:
    missing = []
    if not BOT_TOKEN:
        missing.append("BOT_TOKEN")
    if not CEREBRAS_API_KEY:
        missing.append("CEREBRAS_API_KEY")
    if missing:
        raise SystemExit(
            f"Задайте переменные в .env: {', '.join(missing)}. См. .env.example"
        )


async def main() -> None:
    _check_config()
    logging.getLogger().addFilter(_RedactSecretsFilter())

    kb = KnowledgeBase()
    kb.load()
    logger.info("Loaded %d knowledge chunks (BM25)", kb.chunk_count)

    assistant = Assistant()
    context = DialogContext()
    limiter = RateLimiter()
    messages.init_handlers(kb, assistant, context, limiter)

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(messages.router)

    logger.info("Bot started (Cerebras, streaming=%s)", STREAM_RESPONSES)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

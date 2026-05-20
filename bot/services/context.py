from __future__ import annotations

import json
import logging
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from pathlib import Path

from bot.config import CONTEXT_STORE_PATH, MAX_HISTORY_TURNS

logger = logging.getLogger(__name__)


@dataclass
class Turn:
    role: str
    content: str


class DialogContext:
    def __init__(self, store_path: Path = CONTEXT_STORE_PATH) -> None:
        self._path = store_path
        self._store: dict[int, deque[Turn]] = defaultdict(
            lambda: deque(maxlen=MAX_HISTORY_TURNS * 2)
        )
        self._load()

    def is_new_chat(self, chat_id: int) -> bool:
        return len(self._store[chat_id]) == 0

    def add(self, chat_id: int, role: str, content: str) -> None:
        self._store[chat_id].append(Turn(role=role, content=content))
        self._save()

    def get_messages(self, chat_id: int) -> list[dict[str, str]]:
        return [{"role": t.role, "content": t.content} for t in self._store[chat_id]]

    def clear(self, chat_id: int) -> None:
        self._store.pop(chat_id, None)
        self._save()

    def _load(self) -> None:
        if not self._path.exists():
            return
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            for chat_id_str, turns in raw.items():
                chat_id = int(chat_id_str)
                self._store[chat_id] = deque(
                    (Turn(**t) for t in turns),
                    maxlen=MAX_HISTORY_TURNS * 2,
                )
            logger.info("Restored dialog context for %d chats", len(raw))
        except (json.JSONDecodeError, OSError, TypeError, ValueError):
            logger.warning("Could not load context store, starting fresh")

    def _save(self) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                str(chat_id): [asdict(t) for t in turns]
                for chat_id, turns in self._store.items()
                if turns
            }
            self._path.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            logger.exception("Failed to save dialog context")

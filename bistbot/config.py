"""Configuration loading for the BIST news bot."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


class ConfigError(ValueError):
    """Raised when required settings are missing or invalid."""


def load_dotenv(path: Path | None = None) -> None:
    """Load simple KEY=value pairs without overwriting the process environment."""
    env_path = path or Path(".env")
    if not env_path.is_file():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        key, separator, value = line.partition("=")
        key = key.strip()
        if not separator or not key or not key.replace("_", "").isalnum():
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        os.environ.setdefault(key, value)


def _positive_int(name: str, default: int, minimum: int, maximum: int) -> int:
    raw = os.getenv(name, str(default)).strip()
    try:
        parsed = int(raw)
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer.") from exc
    if not minimum <= parsed <= maximum:
        raise ConfigError(f"{name} must be between {minimum} and {maximum}.")
    return parsed


def read_bot_token() -> str:
    """Return a configured Telegram token, without ever printing it."""
    load_dotenv()
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token or token.lower().startswith(("your_", "replace_", "insert_")):
        raise ConfigError("Set TELEGRAM_BOT_TOKEN in .env before continuing.")
    return token


@dataclass(frozen=True)
class Config:
    telegram_token: str
    chat_id: str
    feed_urls: tuple[str, ...]
    max_articles: int
    poll_timeout_seconds: int
    request_timeout_seconds: int

    @classmethod
    def from_env(cls) -> "Config":
        load_dotenv()
        token = read_bot_token()
        chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
        if not chat_id:
            raise ConfigError("Set TELEGRAM_CHAT_ID in .env before starting the bot.")

        feed_urls = tuple(
            url.strip()
            for url in os.getenv("RSS_FEEDS", "").split(",")
            if url.strip()
        )
        if not feed_urls:
            raise ConfigError("Set at least one URL in RSS_FEEDS.")

        return cls(
            telegram_token=token,
            chat_id=chat_id,
            feed_urls=feed_urls,
            max_articles=_positive_int("MAX_ARTICLES", 5, 1, 10),
            poll_timeout_seconds=_positive_int(
                "POLL_TIMEOUT_SECONDS", 20, 1, 30
            ),
            request_timeout_seconds=_positive_int(
                "REQUEST_TIMEOUT_SECONDS", 15, 1, 60
            ),
        )


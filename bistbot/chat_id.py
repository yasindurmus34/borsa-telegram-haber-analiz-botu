"""Find the private chat ID that sent /start to the configured bot."""

from __future__ import annotations

import time

from .config import ConfigError, read_bot_token
from .telegram import TelegramClient, TelegramError


def main() -> int:
    try:
        token = read_bot_token()
    except ConfigError as exc:
        print(exc)
        return 2

    client = TelegramClient(token)
    print("Telegram'da botunuza özel sohbetten /start gönderin.")
    print("Bu sırada ana bot çalışmıyor olmalı. 2 dakika bekleniyor.")
    offset: int | None = None
    deadline = time.monotonic() + 120

    while time.monotonic() < deadline:
        try:
            updates = client.get_updates(offset=offset, timeout=15)
        except TelegramError as exc:
            print(f"Telegram bağlantı hatası: {exc}")
            return 1
        for update in updates:
            update_id = update.get("update_id")
            if isinstance(update_id, int):
                offset = update_id + 1
            message = update.get("message")
            if not isinstance(message, dict):
                continue
            chat = message.get("chat")
            if not isinstance(chat, dict) or chat.get("type") != "private":
                continue
            text = message.get("text")
            if not isinstance(text, str) or not text.strip():
                continue
            command = text.strip().split(maxsplit=1)[0].split("@", 1)[0]
            if command == "/start":
                print(f"TELEGRAM_CHAT_ID={chat.get('id')}")
                print("Bu değeri .env dosyasına kopyalayın.")
                return 0

    print("Zaman aşımı: /start mesajı alınamadı.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())



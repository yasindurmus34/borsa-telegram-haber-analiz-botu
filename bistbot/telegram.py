"""Small Telegram Bot API client built on Python's standard library."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


class TelegramError(RuntimeError):
    """A Telegram request failed; its text never includes the bot token."""


class TelegramClient:
    def __init__(self, token: str, request_timeout: int = 15) -> None:
        self._token = token
        self._request_timeout = request_timeout

    def _request(self, method: str, payload: dict[str, Any]) -> Any:
        url = f"https://api.telegram.org/bot{self._token}/{method}"
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        timeout = self._request_timeout
        if method == "getUpdates":
            timeout = max(timeout, int(payload.get("timeout", 0)) + 5)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                body = response.read()
        except urllib.error.HTTPError as exc:
            raise TelegramError(
                f"Telegram API request failed (HTTP {exc.code})."
            ) from None
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise TelegramError(
                f"Telegram network request failed ({type(exc).__name__})."
            ) from None

        try:
            result = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise TelegramError("Telegram returned an unreadable response.") from None
        if not result.get("ok"):
            code = result.get("error_code", "unknown")
            raise TelegramError(f"Telegram API rejected the request (code {code}).")
        return result.get("result")

    def get_updates(
        self,
        offset: int | None = None,
        timeout: int = 20,
    ) -> list[dict[str, Any]]:
        payload: dict[str, Any] = {
            "timeout": timeout,
            "allowed_updates": ["message"],
        }
        if offset is not None:
            payload["offset"] = offset
        result = self._request("getUpdates", payload)
        return result if isinstance(result, list) else []

    def send_message(self, chat_id: str, text: str) -> None:
        self._request("sendMessage", {"chat_id": chat_id, "text": text})


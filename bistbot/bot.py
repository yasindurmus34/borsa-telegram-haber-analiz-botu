"""Run the Telegram RSS digest bot."""

from __future__ import annotations

import logging
import time
from datetime import timezone
from urllib.parse import urlsplit

from .config import Config, ConfigError
from .rss import Article, fetch_articles
from .telegram import TelegramClient, TelegramError

LOGGER = logging.getLogger("bistbot")
HELP_TEXT = (
    "Komutlar:\n"
    "/haberler — RSS kaynaklarından son başlıkları getirir\n"
    "/kaynaklar — yapılandırılmış kaynak alan adlarını gösterir\n"
    "/yardim — bu yardım mesajı\n\n"
    "Bot yalnızca başlık ve kaynak bağlantısı paylaşır; fiyat tahmini veya yatırım tavsiyesi üretmez."
)


def _format_article(article: Article) -> str:
    source = article.source.replace("\n", " ").strip()
    title = article.title.replace("\n", " ").strip()
    if article.published_at:
        published = article.published_at.astimezone(timezone.utc).strftime(
            "%Y-%m-%d %H:%M UTC"
        )
        return f"• {title}\n{source} · {published}\n{article.url}"
    return f"• {title}\n{source}\n{article.url}"


def _news_message(config: Config) -> str:
    articles, failed_sources = fetch_articles(
        config.feed_urls,
        max_articles=config.max_articles,
        timeout=config.request_timeout_seconds,
    )
    if not articles:
        suffix = (
            f"\nErişilemeyen kaynak: {', '.join(failed_sources)}"
            if failed_sources
            else ""
        )
        return "Şu anda RSS kaynaklarından başlık alınamadı." + suffix

    text = "📰 BIST haber akışı\n\n" + "\n\n".join(
        _format_article(article) for article in articles
    )
    if failed_sources:
        text += f"\n\nErişilemeyen kaynak: {', '.join(failed_sources)}"
    return text[:3900]


def _source_message(config: Config) -> str:
    hosts = sorted(
        {urlsplit(url).hostname or "geçersiz kaynak" for url in config.feed_urls}
    )
    return "RSS kaynakları:\n" + "\n".join(f"• {host}" for host in hosts)


def _handle_update(
    update: dict[str, object],
    config: Config,
    client: TelegramClient,
) -> None:
    message = update.get("message")
    if not isinstance(message, dict):
        return
    chat = message.get("chat")
    if not isinstance(chat, dict) or str(chat.get("id", "")) != config.chat_id:
        return

    text = message.get("text")
    if not isinstance(text, str) or not text.strip():
        return
    command = text.strip().split(maxsplit=1)[0].split("@", 1)[0].lower()
    if command in {"/start", "/yardim", "/help"}:
        response = "BIST RSS haber botuna hoş geldin.\n\n" + HELP_TEXT
    elif command in {"/haberler", "/news"}:
        response = _news_message(config)
    elif command in {"/kaynaklar", "/sources"}:
        response = _source_message(config)
    else:
        response = "Komut tanınmadı. Yardım için /yardim yaz."
    client.send_message(config.chat_id, response)


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    try:
        config = Config.from_env()
    except ConfigError as exc:
        LOGGER.error("%s", exc)
        return 2

    client = TelegramClient(
        config.telegram_token,
        request_timeout=config.request_timeout_seconds,
    )
    offset: int | None = None
    LOGGER.info("BIST RSS bot started; authorized chat only.")

    while True:
        try:
            updates = client.get_updates(
                offset=offset,
                timeout=config.poll_timeout_seconds,
            )
            for update in updates:
                update_id = update.get("update_id")
                if isinstance(update_id, int):
                    offset = max(offset or 0, update_id + 1)
                try:
                    _handle_update(update, config, client)
                except TelegramError as exc:
                    LOGGER.warning("Could not send a bot response: %s", exc)
        except TelegramError as exc:
            LOGGER.warning("Polling failed: %s", exc)
            time.sleep(3)
        except KeyboardInterrupt:
            LOGGER.info("Bot stopped.")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())


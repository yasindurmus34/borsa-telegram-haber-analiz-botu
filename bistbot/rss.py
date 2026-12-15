"""Read-only RSS and Atom feed parsing."""

from __future__ import annotations

import html
import logging
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from urllib.parse import urlsplit

LOGGER = logging.getLogger(__name__)
MAX_FEED_BYTES = 1_500_000
USER_AGENT = "BISTNewsDigest/1.0 (RSS reader)"


@dataclass(frozen=True)
class Article:
    title: str
    url: str
    source: str
    published_at: datetime | None = None


class _HTMLText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if text:
            self.parts.append(text)


def _clean_text(value: str | None) -> str:
    if not value:
        return ""
    parser = _HTMLText()
    try:
        parser.feed(value)
        parser.close()
        text = " ".join(parser.parts)
    except Exception:
        text = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _first_child(element: ET.Element, name: str) -> ET.Element | None:
    return next((child for child in element if _local_name(child.tag) == name), None)


def _child_text(element: ET.Element, name: str) -> str:
    child = _first_child(element, name)
    return _clean_text(child.text if child is not None else None)


def _parse_date(value: str) -> datetime | None:
    value = value.strip()
    if not value:
        return None
    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _entry_link(entry: ET.Element) -> str:
    for child in entry:
        if _local_name(child.tag) != "link":
            continue
        href = child.attrib.get("href", "").strip()
        relation = child.attrib.get("rel", "alternate").strip().lower()
        if href and relation in {"alternate", ""}:
            return href
        if not href and child.text:
            return child.text.strip()
    return ""


def _feed_items(root: ET.Element, feed_url: str) -> list[Article]:
    root_name = _local_name(root.tag)
    if root_name == "rss":
        container = _first_child(root, "channel")
    elif root_name in {"feed", "rdf"}:
        container = root
    else:
        container = _first_child(root, "channel")
    if container is None:
        return []

    feed_title = _child_text(container, "title")
    host = urlsplit(feed_url).hostname or "RSS source"
    source = feed_title or host
    entries = [
        child for child in container
        if _local_name(child.tag) in {"item", "entry"}
    ]

    articles: list[Article] = []
    for entry in entries:
        title = _child_text(entry, "title")
        url = _entry_link(entry)
        if not title or not url:
            continue
        source_element = _first_child(entry, "source")
        item_source = _clean_text(
            source_element.text if source_element is not None else None
        )
        date_text = (
            _child_text(entry, "published")
            or _child_text(entry, "pubdate")
            or _child_text(entry, "updated")
            or _child_text(entry, "date")
        )
        articles.append(
            Article(
                title=title[:300],
                url=url,
                source=item_source or source,
                published_at=_parse_date(date_text),
            )
        )
    return articles


def fetch_feed(feed_url: str, timeout: int = 15) -> list[Article]:
    """Fetch one configured RSS/Atom URL and return its readable headlines."""
    parts = urlsplit(feed_url)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError("Feed URL must use HTTP or HTTPS.")

    request = urllib.request.Request(
        feed_url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = response.read(MAX_FEED_BYTES + 1)
    if len(payload) > MAX_FEED_BYTES:
        raise ValueError("Feed is larger than the configured size limit.")

    root = ET.fromstring(payload)
    return _feed_items(root, feed_url)


def fetch_articles(
    feed_urls: tuple[str, ...],
    max_articles: int,
    timeout: int,
) -> tuple[list[Article], list[str]]:
    """Fetch each feed independently so one bad source does not stop the digest."""
    by_url: dict[str, Article] = {}
    errors: list[str] = []

    for feed_url in feed_urls:
        host = urlsplit(feed_url).hostname or "unknown source"
        try:
            for article in fetch_feed(feed_url, timeout=timeout):
                by_url.setdefault(article.url, article)
        except (
            urllib.error.URLError,
            TimeoutError,
            ET.ParseError,
            ValueError,
            OSError,
        ) as exc:
            LOGGER.warning("RSS source %s failed (%s).", host, type(exc).__name__)
            errors.append(host)

    articles = sorted(
        by_url.values(),
        key=lambda article: article.published_at
        or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )
    return articles[:max_articles], errors


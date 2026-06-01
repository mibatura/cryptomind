from datetime import datetime, timedelta, timezone
from typing import Any

import requests

from config import NEWSAPI_KEY, NEWSAPI_URL, NEWS_DOMAINS, NEWS_LIMIT


GENERAL_MARKET_QUERY = (
    '("crypto market" OR cryptocurrency OR bitcoin OR ethereum OR altcoins OR ETF OR regulation OR blockchain) '
    'AND (crypto OR cryptocurrency OR blockchain OR bitcoin OR ethereum)'
)

TICKER_NEWS_PROFILES: dict[str, dict[str, Any]] = {
    "BTCUSDT": {
        "ticker": "BTC",
        "primary_query": '(Bitcoin OR BTC OR "bitcoin price" OR "spot bitcoin ETF")',
        "fallback_query": '(Bitcoin OR BTC)',
        "title_terms": ["bitcoin", "btc", "spot bitcoin etf"],
        "text_terms": ["bitcoin", "btc"],
        "negative_terms": ["ethereum only", "ether only"],
        "min_score": 2,
    },
    "ETHUSDT": {
        "ticker": "ETH",
        "primary_query": '(Ethereum OR ETH OR ether OR "ethereum price" OR "spot ether ETF")',
        "fallback_query": '(Ethereum OR ETH OR ether)',
        "title_terms": ["ethereum", "ether", "eth", "spot ether etf"],
        "text_terms": ["ethereum", "ether", "eth"],
        "negative_terms": ["bitcoin only", "btc only"],
        "min_score": 2,
    },
    "SOLUSDT": {
        "ticker": "SOL",
        "primary_query": '(Solana OR "solana network" OR "sol token" OR "solana price")',
        "fallback_query": '(Solana OR "solana network" OR "sol token")',
        "title_terms": ["solana", "solana network", "sol token", "solana price"],
        "text_terms": ["solana", "solana network", "sol token"],
        "negative_terms": ["solar", "solution", "solidity", "solv", "solvency"],
        "min_score": 3,
    },
    "TONUSDT": {
        "ticker": "TON",
        "primary_query": '("Toncoin" OR "The Open Network" OR "TON token" OR "Telegram wallet" OR "Telegram blockchain")',
        "fallback_query": '("Toncoin" OR "The Open Network" OR "TON token" OR "Telegram wallet")',
        "title_terms": ["toncoin", "the open network", "ton token", "telegram wallet", "telegram blockchain"],
        "text_terms": ["toncoin", "the open network", "ton token", "telegram wallet", "telegram blockchain"],
        "negative_terms": ["tonight", "tons of", "ton of", "tonne", "newton", "hampton", "skeleton"],
        "min_score": 2,
    },
    "XRPUSDT": {
        "ticker": "XRP",
        "primary_query": '(XRP OR Ripple OR "XRP token" OR "Ripple lawsuit" OR "XRP ETF")',
        "fallback_query": '(XRP OR Ripple)',
        "title_terms": ["xrp", "ripple", "xrp token", "ripple lawsuit", "xrp etf"],
        "text_terms": ["xrp", "ripple"],
        "negative_terms": ["ripple effect", "solar ripple"],
        "min_score": 3,
    },
}


def _normalize_text(value: Any) -> str:
    return " ".join(str(value or "").strip().lower().split())


def _contains_any(text: str, terms: list[str]) -> bool:
    return any(term in text for term in terms)


def _format_published_at(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return ""

    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(timezone.utc)
        return dt.strftime("%Y-%m-%d %H:%M UTC")
    except ValueError:
        return raw


def _parse_published_at(value: str) -> datetime:
    raw = (value or "").strip()
    if not raw:
        return datetime.min.replace(tzinfo=timezone.utc)

    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError:
        return datetime.min.replace(tzinfo=timezone.utc)


def _request_news(query: str, limit: int, sort_by: str = "publishedAt") -> tuple[list[dict], str | None]:
    if not NEWSAPI_KEY:
        return [], "disabled"

    date_from = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%d")

    params = {
        "q": query,
        "domains": NEWS_DOMAINS,
        "searchIn": "title,description,content",
        "language": "en",
        "sortBy": sort_by,
        "pageSize": limit,
        "from": date_from,
        "apiKey": NEWSAPI_KEY,
    }

    try:
        response = requests.get(NEWSAPI_URL, params=params, timeout=20)
        response.raise_for_status()
        payload = response.json()
        articles = payload.get("articles", [])
    except Exception:
        return [], "error"

    normalized: list[dict] = []
    for item in articles:
        published_raw = item.get("publishedAt", "")
        normalized.append(
            {
                "title": (item.get("title") or "Без заголовка").strip(),
                "source": ((item.get("source") or {}).get("name") or "Unknown").strip(),
                "url": (item.get("url") or "").strip(),
                "published_at": _format_published_at(published_raw),
                "published_at_raw": published_raw,
                "description": (item.get("description") or "").strip(),
                "content": (item.get("content") or "").strip(),
            }
        )

    return normalized, None


def _deduplicate_articles(articles: list[dict]) -> list[dict]:
    unique_items: list[dict] = []
    seen_titles: set[str] = set()
    seen_urls: set[str] = set()

    for article in articles:
        title_key = _normalize_text(article.get("title"))
        url_key = _normalize_text(article.get("url"))

        if not title_key:
            continue
        if title_key in seen_titles:
            continue
        if url_key and url_key in seen_urls:
            continue

        seen_titles.add(title_key)
        if url_key:
            seen_urls.add(url_key)

        unique_items.append(article)

    return unique_items


def _cleanup_article(article: dict) -> dict:
    return {
        "title": article.get("title", "Без заголовка"),
        "source": article.get("source", "Unknown"),
        "url": article.get("url", ""),
        "published_at": article.get("published_at", ""),
        "description": article.get("description", ""),
    }


def _score_ticker_article(symbol: str, article: dict) -> int:
    profile = TICKER_NEWS_PROFILES[symbol]

    title = _normalize_text(article.get("title"))
    description = _normalize_text(article.get("description"))
    content = _normalize_text(article.get("content"))
    text = f"{title} {description} {content}".strip()

    score = 0

    if _contains_any(title, profile["title_terms"]):
        score += 4

    if _contains_any(text, profile["text_terms"]):
        score += 2

    if article.get("description"):
        score += 1
    if article.get("content"):
        score += 1

    if _contains_any(text, profile["negative_terms"]):
        score -= 5

    if "crypto market" in text and not _contains_any(title, profile["title_terms"]):
        score -= 2
    if "market roundup" in text or "daily recap" in text:
        score -= 2

    return score


def _passes_ticker_filter(symbol: str, article: dict) -> bool:
    profile = TICKER_NEWS_PROFILES[symbol]

    title = _normalize_text(article.get("title"))
    description = _normalize_text(article.get("description"))
    content = _normalize_text(article.get("content"))
    text = f"{title} {description} {content}".strip()

    if _contains_any(text, profile["negative_terms"]):
        return False

    if symbol == "TONUSDT":
        title_has_ton = _contains_any(title, profile["title_terms"])
        text_has_ton = _contains_any(text, profile["text_terms"])
        telegram_in_title = "telegram" in title
        return title_has_ton or (telegram_in_title and text_has_ton)

    if symbol in {"SOLUSDT", "XRPUSDT"}:
        return _contains_any(title, profile["title_terms"]) and _contains_any(text, profile["text_terms"])

    return _contains_any(title, profile["title_terms"]) or _contains_any(text, profile["text_terms"])


def get_general_market_news_payload(limit: int = NEWS_LIMIT) -> dict:
    if not NEWSAPI_KEY:
        return {
            "status": "disabled",
            "message": "Загальні новини ринку недоступні: не задано NEWSAPI_KEY.",
            "empty_text": "Новинний API недоступний, тому загальний ринковий фон зараз не завантажено.",
            "articles": [],
        }

    pool, error = _request_news(GENERAL_MARKET_QUERY, max(limit * 2, 10))
    if error == "error":
        return {
            "status": "error",
            "message": "Не вдалося завантажити загальні новини ринку через зовнішній API.",
            "empty_text": "Загальні новини ринку тимчасово недоступні через помилку зовнішнього сервісу.",
            "articles": [],
        }

    pool = _deduplicate_articles(pool)
    articles = [_cleanup_article(article) for article in pool[:limit]]
    if articles:
        return {
            "status": "ok",
            "message": "Загальний ринковий фон завантажено успішно.",
            "empty_text": "Загальні новини ринку недоступні або не знайдені за поточним запитом.",
            "articles": articles,
        }

    return {
        "status": "empty",
        "message": "За поточним запитом не знайдено загальних новин ринку.",
        "empty_text": "За поточним запитом не знайдено загальних новин ринку.",
        "articles": [],
    }


def get_pair_news_payload(symbol: str, limit: int = NEWS_LIMIT) -> dict:
    symbol = symbol.upper()
    profile = TICKER_NEWS_PROFILES.get(symbol)
    ticker = symbol.replace("USDT", "")

    if not profile:
        return {
            "status": "empty",
            "message": f"Для тикера {ticker} не налаштовано окремий новинний профіль.",
            "empty_text": f"Для тикера {ticker} не налаштовано окремий новинний профіль.",
            "articles": [],
        }

    if not NEWSAPI_KEY:
        return {
            "status": "disabled",
            "message": f"Окремі новини по тикеру {ticker} недоступні: не задано NEWSAPI_KEY.",
            "empty_text": f"Новинний API недоступний, тому окремі новини по тикеру {ticker} зараз не завантажено.",
            "articles": [],
        }

    primary_pool, primary_error = _request_news(profile["primary_query"], max(limit * 4, 16))
    fallback_pool, fallback_error = _request_news(profile["fallback_query"], max(limit * 3, 12))

    if primary_error == "error" and fallback_error == "error":
        return {
            "status": "error",
            "message": f"Не вдалося завантажити окремі новини по тикеру {ticker} через зовнішній API.",
            "empty_text": f"Окремі новини по тикеру {ticker} тимчасово недоступні через помилку зовнішнього сервісу.",
            "articles": [],
        }

    combined_pool = _deduplicate_articles(primary_pool + fallback_pool)

    ranked: list[dict] = []
    for article in combined_pool:
        if not _passes_ticker_filter(symbol, article):
            continue

        score = _score_ticker_article(symbol, article)
        if score < profile["min_score"]:
            continue

        ranked.append(
            {
                **article,
                "relevance_score": score,
            }
        )

    ranked.sort(
        key=lambda item: (item["relevance_score"], _parse_published_at(item.get("published_at_raw", ""))),
        reverse=True,
    )

    if ranked:
        return {
            "status": "ok",
            "message": f"Знайдено окремі новини по тикеру {ticker}.",
            "empty_text": f"Для тикера {ticker} зараз не знайдено достатньо релевантних новин.",
            "articles": [_cleanup_article(article) for article in ranked[:limit]],
        }

    soft_result: list[dict] = []
    for article in combined_pool:
        title = _normalize_text(article.get("title"))
        if _contains_any(title, profile["title_terms"]):
            soft_result.append(_cleanup_article(article))
        if len(soft_result) >= limit:
            break

    if soft_result:
        return {
            "status": "soft",
            "message": f"Для тикера {ticker} не знайдено достатньо сильних збігів, тому показано лише слабко релевантні заголовки.",
            "empty_text": f"Для тикера {ticker} зараз не знайдено достатньо релевантних новин.",
            "articles": soft_result,
        }

    return {
        "status": "empty",
        "message": f"Для тикера {ticker} зараз не знайдено окремих релевантних новин.",
        "empty_text": f"Для тикера {ticker} зараз не знайдено окремих релевантних новин. За потреби переключись на вкладку ринкового фону.",
        "articles": [],
    }


def get_general_market_news(limit: int = NEWS_LIMIT) -> list[dict]:
    return get_general_market_news_payload(limit=limit)["articles"]


def get_pair_news(symbol: str, limit: int = NEWS_LIMIT) -> list[dict]:
    """
    Ім'я функції залишено для сумісності з app.py,
    але фактично тут повертаються новини по тикеру активу.
    """
    return get_pair_news_payload(symbol=symbol, limit=limit)["articles"]
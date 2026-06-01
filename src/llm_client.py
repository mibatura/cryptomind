import requests

from config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_URL_TEMPLATE, PAIR_META


def _lang(code: str | None) -> str:
    return "en" if code == "en" else "uk"


def _format_news_block(items: list[dict], empty_text: str) -> str:
    lines = []
    for item in items[:5]:
        title = item.get("title", "").strip()
        source = item.get("source", "").strip()
        if not title:
            continue
        lines.append(f"- {title} ({source})" if source else f"- {title}")
    if not lines:
        return f"- {empty_text}"
    return "\n".join(lines)


def get_llm_runtime_state(language_code: str = "uk") -> dict:
    lang = _lang(language_code)
    if not GEMINI_API_KEY:
        return {
            "status": "disabled",
            "message": (
                "LLM analytics are temporarily unavailable: GEMINI_API_KEY is not configured."
                if lang == "en"
                else "LLM-аналітика тимчасово недоступна: не задано GEMINI_API_KEY."
            ),
            "text": None,
        }
    return {
        "status": "ready",
        "message": (
            "The LLM module is ready to generate a market brief."
            if lang == "en"
            else "LLM-модуль готовий до формування аналітичної довідки."
        ),
        "text": None,
    }


def build_prompt(
    symbol: str,
    snapshot: dict,
    pair_news: list[dict],
    general_news: list[dict],
    language_code: str = "uk",
) -> str:
    lang = _lang(language_code)
    pair_label = PAIR_META[symbol]["label"]
    asset_name = PAIR_META[symbol]["asset_name"]
    ticker = symbol.replace("USDT", "")

    if lang == "en":
        ticker_news_block = _format_news_block(pair_news, f"No separate ticker news found for {ticker}.")
        general_news_block = _format_news_block(general_news, "General market news are unavailable.")
        return f"""
You are helping with the CryptoMind diploma project as a neutral analytical assistant.
Generate a short English market brief.

Requirements:
- do not give investment advice;
- do not use wording like buy / sell / enter a position;
- do not call the result a trading signal;
- keep the tone neutral, analytical, and restrained;
- if the model state is neutral, explicitly mention increased uncertainty;
- combine the model conclusion, technical background, and news context;
- the answer must be in English;
- structure the answer into exactly 4 short blocks with these headings:
  Model state:
  Technical background:
  News context:
  Uncertainty level:
- each block should contain 1-2 short sentences;
- do not use bullet lists in the final answer.

Asset: {asset_name}
Ticker: {ticker}
Pair in the interface: {pair_label}

Current model state:
- Analytical assessment: {snapshot['model_label']}
- State explanation: {snapshot['model_summary']}
- Growth probability: {snapshot['prob_up']}
- Decline probability: {snapshot['prob_down']}
- Neutral state: {snapshot['is_neutral']}
- Neutral/down boundary: {snapshot['down_threshold']}
- Neutral/up boundary: {snapshot['up_threshold']}

Current market and technical data:
- Current price: {snapshot['price']}
- RSI(14): {snapshot['rsi_14']}
- MACD: {snapshot['macd']}
- Return 24h: {snapshot['return_24h']}
- Return 72h: {snapshot['return_72h']}
- Volatility 24h: {snapshot['volatility_24h']}
- Volume change 24h: {snapshot['volume_change_24h']}
- Price vs SMA24: {snapshot['price_vs_sma_24']}
- Latest feature timestamp: {snapshot['datetime']}

Ticker-specific news:
{ticker_news_block}

General market background:
{general_news_block}
""".strip()

    ticker_news_block = _format_news_block(pair_news, f"Окремі новини по тикеру {ticker} не знайдені.")
    general_news_block = _format_news_block(general_news, "Загальний новинний фон ринку недоступний.")
    return f"""
Ти допомагаєш у дипломному проєкті CryptoMind як нейтральний аналітичний помічник.
Сформуй коротку українську ринкову довідку.

Вимоги:
- не давай інвестиційних порад;
- не використовуй формулювання купити / продати / входити в позицію;
- не називай результат торговим сигналом;
- стиль має бути нейтральним, аналітичним і стриманим;
- якщо стан моделі нейтральний, прямо вкажи на підвищену невизначеність;
- поєднай модельний висновок, технічний фон і новинний контекст;
- відповідь має бути українською мовою;
- побудуй відповідь рівно у 4 коротких блоках з такими заголовками:
  Стан моделі:
  Технічний фон:
  Новинний контекст:
  Рівень невизначеності:
- у кожному блоці дай 1-2 короткі речення;
- не використовуй марковані списки у відповіді.

Актив: {asset_name}
Тикер: {ticker}
Пара в інтерфейсі: {pair_label}

Поточний модельний стан:
- Аналітична оцінка: {snapshot['model_label']}
- Пояснення стану: {snapshot['model_summary']}
- Ймовірність зростання: {snapshot['prob_up']}
- Ймовірність зниження: {snapshot['prob_down']}
- Нейтральний стан: {snapshot['is_neutral']}
- Межа neutral/down: {snapshot['down_threshold']}
- Межа neutral/up: {snapshot['up_threshold']}

Поточні ринкові та технічні дані:
- Поточна ціна: {snapshot['price']}
- RSI(14): {snapshot['rsi_14']}
- MACD: {snapshot['macd']}
- Return 24h: {snapshot['return_24h']}
- Return 72h: {snapshot['return_72h']}
- Volatility 24h: {snapshot['volatility_24h']}
- Volume change 24h: {snapshot['volume_change_24h']}
- Price vs SMA24: {snapshot['price_vs_sma_24']}
- Остання дата ознак: {snapshot['datetime']}

Окремі новини по тикеру:
{ticker_news_block}

Загальний фон ринку:
{general_news_block}
""".strip()


def generate_market_brief_payload(
    symbol: str,
    snapshot: dict,
    pair_news: list[dict],
    general_news: list[dict],
    language_code: str = "uk",
) -> dict:
    lang = _lang(language_code)
    runtime_state = get_llm_runtime_state(language_code=lang)
    if runtime_state["status"] == "disabled":
        return runtime_state

    url = GEMINI_URL_TEMPLATE.format(model=GEMINI_MODEL)
    prompt = build_prompt(
        symbol=symbol,
        snapshot=snapshot,
        pair_news=pair_news,
        general_news=general_news,
        language_code=lang,
    )

    payload = {"contents": [{"parts": [{"text": prompt}]}]}

    try:
        response = requests.post(f"{url}?key={GEMINI_API_KEY}", json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        candidates = data.get("candidates", [])
        if not candidates:
            return {
                "status": "empty",
                "message": (
                    "The LLM module did not return a text response. Please try again later."
                    if lang == "en"
                    else "LLM-модуль не повернув текстової відповіді. Спробуй оновити аналітику пізніше."
                ),
                "text": None,
            }

        parts = candidates[0].get("content", {}).get("parts", [])
        text_parts = [part.get("text", "") for part in parts if part.get("text")]
        result = "\n".join(text_parts).strip()
        if not result:
            return {
                "status": "empty",
                "message": (
                    "The LLM module returned no meaningful text. Please try again."
                    if lang == "en"
                    else "LLM-модуль не повернув змістовного тексту. Спробуй оновити аналітику повторно."
                ),
                "text": None,
            }

        return {
            "status": "ok",
            "message": (
                "The market brief was generated successfully."
                if lang == "en"
                else "Аналітичну довідку сформовано успішно."
            ),
            "text": result,
        }
    except Exception:
        return {
            "status": "error",
            "message": (
                "LLM analytics are temporarily unavailable due to an external service error."
                if lang == "en"
                else "LLM-аналітика тимчасово недоступна через помилку зовнішнього сервісу."
            ),
            "text": None,
        }


def generate_market_brief(
    symbol: str,
    snapshot: dict,
    pair_news: list[dict],
    general_news: list[dict],
    language_code: str = "uk",
) -> str | None:
    payload = generate_market_brief_payload(
        symbol=symbol,
        snapshot=snapshot,
        pair_news=pair_news,
        general_news=general_news,
        language_code=language_code,
    )
    return payload.get("text")

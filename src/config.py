from pathlib import Path
import os
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent


load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
FEATURES_DIR = DATA_DIR / "features"
BACKTEST_DIR = DATA_DIR / "backtests"
MODELS_DIR = BASE_DIR / "models"

for folder in [DATA_DIR, RAW_DIR, FEATURES_DIR, BACKTEST_DIR, MODELS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "TONUSDT", "XRPUSDT"]

PAIR_META = {
    "BTCUSDT": {
        "label": "BTC / USDT",
        "asset_name": "Bitcoin",
        "news_query": '(bitcoin OR BTC OR "crypto market")',
    },
    "ETHUSDT": {
        "label": "ETH / USDT",
        "asset_name": "Ethereum",
        "news_query": '(ethereum OR ETH OR "crypto market")',
    },
    "SOLUSDT": {
        "label": "SOL / USDT",
        "asset_name": "Solana",
        "news_query": '(solana OR SOL OR "crypto market")',
    },
    "TONUSDT": {
        "label": "TON / USDT",
        "asset_name": "Toncoin",
        "news_query": '(toncoin OR TON OR telegram crypto OR "crypto market")',
    },
    "XRPUSDT": {
        "label": "XRP / USDT",
        "asset_name": "XRP",
        "news_query": '(XRP OR ripple OR "crypto market")',
    },
}

BINANCE_BASE_URL = "https://data-api.binance.vision"
INTERVAL = "1h"
DAYS_TO_KEEP = 730
BINANCE_LIMIT = 1000

HORIZON_HOURS = 24

DEFAULT_MODEL_THRESHOLD = 0.40
DEFAULT_DISPLAY_DOWN_THRESHOLD = 0.40
DEFAULT_DISPLAY_UP_THRESHOLD = 0.60

# Backward-compatible aliases for older code paths.
MODEL_THRESHOLD = DEFAULT_MODEL_THRESHOLD
DISPLAY_DOWN_THRESHOLD = DEFAULT_DISPLAY_DOWN_THRESHOLD
DISPLAY_UP_THRESHOLD = DEFAULT_DISPLAY_UP_THRESHOLD

# Per-symbol threshold profiles. These act as safe defaults before rolling
# backtest summaries are generated for every pair.
SYMBOL_THRESHOLD_PROFILES = {
    symbol: {
        "model_threshold": DEFAULT_MODEL_THRESHOLD,
        "display_down_threshold": DEFAULT_DISPLAY_DOWN_THRESHOLD,
        "display_up_threshold": DEFAULT_DISPLAY_UP_THRESHOLD,
    }
    for symbol in SYMBOLS
}

# Backtest settings are centralized here so the research mode can be changed
# without editing the backtest script itself.
BACKTEST_TRAIN_WINDOW = 300
BACKTEST_TEST_WINDOW = 50
BACKTEST_STEP = 100
BACKTEST_THRESHOLD_CANDIDATES = [0.40, 0.45, 0.50, 0.55, 0.60]

CATBOOST_PARAMS = {
    "iterations": 100,
    "depth": 6,
    "learning_rate": 0.05,
    "loss_function": "Logloss",
    "eval_metric": "F1",
    "random_seed": 42,
    "verbose": False,
}

NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "").strip()
NEWSAPI_URL = "https://newsapi.org/v2/everything"
NEWS_DOMAINS = "coindesk.com,cointelegraph.com,decrypt.co,theblock.co"
NEWS_LIMIT = 6

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite").strip()
GEMINI_URL_TEMPLATE = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def resolve_display_thresholds(model_threshold: float) -> tuple[float, float]:
    threshold = float(model_threshold)
    mirrored_threshold = 1.0 - threshold
    display_down = min(threshold, mirrored_threshold)
    display_up = max(threshold, mirrored_threshold)
    return round(display_down, 4), round(display_up, 4)


def get_threshold_profile(symbol: str) -> dict[str, float]:
    symbol = symbol.upper()
    if symbol not in SYMBOLS:
        raise ValueError(f"Невідомий символ: {symbol}")

    profile = SYMBOL_THRESHOLD_PROFILES.get(symbol, {})
    model_threshold = float(profile.get("model_threshold", DEFAULT_MODEL_THRESHOLD))

    default_down, default_up = resolve_display_thresholds(model_threshold)
    display_down_threshold = float(profile.get("display_down_threshold", default_down))
    display_up_threshold = float(profile.get("display_up_threshold", default_up))

    return {
        "model_threshold": round(model_threshold, 4),
        "display_down_threshold": round(display_down_threshold, 4),
        "display_up_threshold": round(display_up_threshold, 4),
    }


def raw_path(symbol: str) -> Path:
    return RAW_DIR / f"{symbol}_hourly.csv"


def feature_path(symbol: str) -> Path:
    return FEATURES_DIR / f"{symbol}_features.csv"


def model_dir(symbol: str) -> Path:
    path = MODELS_DIR / symbol
    path.mkdir(parents=True, exist_ok=True)
    return path


def backtest_summary_path(symbol: str) -> Path:
    return BACKTEST_DIR / f"{symbol}_catboost_threshold_summary.csv"


def backtest_detailed_path(symbol: str) -> Path:
    return BACKTEST_DIR / f"{symbol}_catboost_threshold_detailed.csv"

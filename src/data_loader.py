import time
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests

from config import (
    BINANCE_BASE_URL,
    BINANCE_LIMIT,
    DAYS_TO_KEEP,
    INTERVAL,
    SYMBOLS,
    raw_path,
)


def interval_to_milliseconds(interval: str) -> int:
    unit = interval[-1]
    value = int(interval[:-1])

    if unit == "m":
        return value * 60 * 1000
    if unit == "h":
        return value * 60 * 60 * 1000
    if unit == "d":
        return value * 24 * 60 * 60 * 1000

    raise ValueError(f"Неподдерживаемый интервал: {interval}")


def fetch_klines_chunk(
    symbol: str,
    interval: str,
    start_time_ms: int,
    end_time_ms: int,
    limit: int = BINANCE_LIMIT,
) -> list[list]:
    url = f"{BINANCE_BASE_URL}/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "startTime": start_time_ms,
        "endTime": end_time_ms,
        "limit": limit,
    }
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def normalize_klines(rows: list[list]) -> pd.DataFrame:
    columns = [
        "open_time",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "close_time",
        "quote_asset_volume",
        "number_of_trades",
        "taker_buy_base_asset_volume",
        "taker_buy_quote_asset_volume",
        "ignore",
    ]

    df = pd.DataFrame(rows, columns=columns)
    if df.empty:
        return df

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["datetime"] = pd.to_datetime(df["open_time"], unit="ms", utc=True).dt.tz_convert(None)
    df = df[["datetime", "open", "high", "low", "close", "volume"]]
    return df


def load_existing(symbol: str) -> pd.DataFrame:
    path = raw_path(symbol)
    if not path.exists():
        return pd.DataFrame(columns=["datetime", "open", "high", "low", "close", "volume"])

    df = pd.read_csv(path)
    if df.empty:
        return pd.DataFrame(columns=["datetime", "open", "high", "low", "close", "volume"])

    df["datetime"] = pd.to_datetime(df["datetime"])
    return df


def trim_rolling_window(df: pd.DataFrame, days_to_keep: int) -> pd.DataFrame:
    if df.empty:
        return df

    latest_dt = df["datetime"].max()
    cutoff = latest_dt - pd.Timedelta(days=days_to_keep)
    df = df[df["datetime"] >= cutoff].copy()
    df = df.drop_duplicates(subset=["datetime"]).sort_values("datetime").reset_index(drop=True)
    return df


def update_symbol_data(symbol: str, days_to_keep: int = DAYS_TO_KEEP) -> tuple[pd.DataFrame, bool]:
    existing_df = load_existing(symbol)

    now_utc = datetime.now(timezone.utc)
    end_time_ms = int(now_utc.timestamp() * 1000)
    step_ms = interval_to_milliseconds(INTERVAL)

    if existing_df.empty:
        start_dt = now_utc - timedelta(days=days_to_keep)
        current_start = int(start_dt.timestamp() * 1000)
    else:
        last_dt = existing_df["datetime"].max()
        current_start = int((last_dt.to_pydatetime().replace(tzinfo=timezone.utc).timestamp() * 1000)) + step_ms

    all_new_rows: list[list] = []

    while current_start < end_time_ms:
        chunk = fetch_klines_chunk(
            symbol=symbol,
            interval=INTERVAL,
            start_time_ms=current_start,
            end_time_ms=end_time_ms,
            limit=BINANCE_LIMIT,
        )

        if not chunk:
            break

        all_new_rows.extend(chunk)

        last_open_time = int(chunk[-1][0])
        next_start = last_open_time + step_ms

        if next_start <= current_start:
            break

        current_start = next_start

        print(
            f"{symbol} | загружено новых свечей: {len(all_new_rows)} | "
            f"последняя дата: {pd.to_datetime(last_open_time, unit='ms')}"
        )

        if len(chunk) < BINANCE_LIMIT:
            break

        time.sleep(0.15)

    updated = False

    if all_new_rows:
        new_df = normalize_klines(all_new_rows)
        full_df = pd.concat([existing_df, new_df], ignore_index=True)
        full_df = full_df.drop_duplicates(subset=["datetime"]).sort_values("datetime").reset_index(drop=True)
        full_df = trim_rolling_window(full_df, days_to_keep)
        updated = True
    else:
        full_df = trim_rolling_window(existing_df, days_to_keep)

    full_df.to_csv(raw_path(symbol), index=False)
    return full_df, updated


def update_all_symbols() -> None:
    for symbol in SYMBOLS:
        print(f"\n=== Обновление {symbol} ===")
        df, updated = update_symbol_data(symbol)
        print(f"{symbol} | строк: {len(df)} | обновлено: {updated}")
        if not df.empty:
            print("От:", df["datetime"].min())
            print("До:", df["datetime"].max())


if __name__ == "__main__":
    update_all_symbols()
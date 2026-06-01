from pathlib import Path
from typing import Any

import pandas as pd

from config import BASE_DIR, HORIZON_HOURS, PAIR_META


PREDICTIONS_DIR = BASE_DIR / "data" / "predictions"
PREDICTIONS_DIR.mkdir(parents=True, exist_ok=True)
PREDICTION_HISTORY_FILE = PREDICTIONS_DIR / "prediction_history.csv"

HISTORY_COLUMNS = [
    "prediction_key",
    "symbol",
    "pair_label",
    "market_datetime",
    "target_datetime",
    "prediction_created_at",
    "last_synced_at",
    "horizon_hours",
    "price_at_prediction",
    "prob_up",
    "prob_down",
    "model_label",
    "predicted_direction",
    "model_threshold",
    "display_down_threshold",
    "display_up_threshold",
    "actual_price",
    "actual_change",
    "actual_direction",
    "is_correct",
    "status",
    "resolved_at",
]

DATETIME_COLUMNS = [
    "market_datetime",
    "target_datetime",
    "prediction_created_at",
    "last_synced_at",
    "resolved_at",
]


def get_prediction_history_path() -> Path:
    return PREDICTION_HISTORY_FILE


def _utc_now_naive() -> pd.Timestamp:
    return pd.Timestamp.utcnow().tz_localize(None)


def _empty_history() -> pd.DataFrame:
    return pd.DataFrame(columns=HISTORY_COLUMNS)


def _read_history() -> pd.DataFrame:
    path = get_prediction_history_path()
    if not path.exists():
        return _empty_history()

    df = pd.read_csv(path)
    if df.empty:
        return _empty_history()

    for column in HISTORY_COLUMNS:
        if column not in df.columns:
            df[column] = pd.NA

    for column in DATETIME_COLUMNS:
        df[column] = pd.to_datetime(df[column], errors="coerce")

    return df[HISTORY_COLUMNS].copy()


def _write_history(df: pd.DataFrame) -> None:
    path = get_prediction_history_path()
    safe_df = df.copy()
    safe_df = safe_df[HISTORY_COLUMNS]
    safe_df = safe_df.sort_values(by=["market_datetime", "symbol"], ascending=[False, True]).reset_index(drop=True)
    safe_df.to_csv(path, index=False)


def _make_prediction_key(symbol: str, market_datetime: pd.Timestamp) -> str:
    dt = pd.to_datetime(market_datetime)
    return f"{symbol.upper()}__{dt.strftime('%Y-%m-%d %H:%M:%S')}"


def resolve_predicted_direction(model_label: str) -> str:
    label = str(model_label or "").upper()
    if "ЗРОСТ" in label:
        return "UP"
    if "ЗНИЖ" in label:
        return "DOWN"
    return "NEUTRAL"


def resolve_actual_direction(actual_change: float | None) -> str | None:
    if actual_change is None or pd.isna(actual_change):
        return None
    if actual_change > 0:
        return "UP"
    if actual_change < 0:
        return "DOWN"
    return "FLAT"


def _resolve_history_rows(history_df: pd.DataFrame, raw_df: pd.DataFrame, symbol: str | None = None) -> tuple[pd.DataFrame, int]:
    if history_df.empty or raw_df.empty:
        return history_df, 0

    working_df = raw_df.copy()
    working_df["datetime"] = pd.to_datetime(working_df["datetime"], errors="coerce")
    working_df = working_df.dropna(subset=["datetime", "close"])
    working_df = working_df.drop_duplicates(subset=["datetime"]).sort_values("datetime")

    if working_df.empty:
        return history_df, 0

    close_lookup = working_df.set_index("datetime")["close"].to_dict()

    mask = history_df["status"].fillna("pending").eq("pending")
    if symbol:
        mask &= history_df["symbol"].eq(symbol.upper())

    resolved_count = 0

    for idx in history_df.index[mask]:
        target_dt = pd.to_datetime(history_df.at[idx, "target_datetime"], errors="coerce")
        if pd.isna(target_dt):
            continue
        if target_dt not in close_lookup:
            continue

        actual_price = float(close_lookup[target_dt])
        price_at_prediction = pd.to_numeric(history_df.at[idx, "price_at_prediction"], errors="coerce")
        actual_change = None
        if pd.notna(price_at_prediction) and float(price_at_prediction) != 0:
            actual_change = (actual_price / float(price_at_prediction)) - 1.0

        actual_direction = resolve_actual_direction(actual_change)
        predicted_direction = str(history_df.at[idx, "predicted_direction"] or "NEUTRAL")

        if predicted_direction == "NEUTRAL" or actual_direction in {None, "FLAT"}:
            is_correct = pd.NA
        else:
            is_correct = (predicted_direction == actual_direction)

        history_df.at[idx, "actual_price"] = round(actual_price, 8)
        history_df.at[idx, "actual_change"] = round(actual_change, 8) if actual_change is not None else pd.NA
        history_df.at[idx, "actual_direction"] = actual_direction
        history_df.at[idx, "is_correct"] = is_correct
        history_df.at[idx, "status"] = "resolved"
        history_df.at[idx, "resolved_at"] = target_dt
        resolved_count += 1

    return history_df, resolved_count


def sync_prediction_history(
    symbol: str,
    market_datetime: Any,
    price_at_prediction: float,
    prob_up: float,
    prob_down: float,
    model_label: str,
    model_threshold: float,
    display_down_threshold: float,
    display_up_threshold: float,
    raw_df: pd.DataFrame | None = None,
) -> dict[str, Any]:
    symbol = symbol.upper()
    market_dt = pd.to_datetime(market_datetime)
    target_dt = market_dt + pd.Timedelta(hours=HORIZON_HOURS)
    now_dt = _utc_now_naive()
    prediction_key = _make_prediction_key(symbol, market_dt)
    pair_label = PAIR_META.get(symbol, {}).get("label", symbol)
    predicted_direction = resolve_predicted_direction(model_label)

    history_df = _read_history()
    existing_mask = history_df["prediction_key"].eq(prediction_key) if not history_df.empty else pd.Series(dtype=bool)

    record = {
        "prediction_key": prediction_key,
        "symbol": symbol,
        "pair_label": pair_label,
        "market_datetime": market_dt,
        "target_datetime": target_dt,
        "prediction_created_at": now_dt,
        "last_synced_at": now_dt,
        "horizon_hours": HORIZON_HOURS,
        "price_at_prediction": round(float(price_at_prediction), 8),
        "prob_up": round(float(prob_up), 8),
        "prob_down": round(float(prob_down), 8),
        "model_label": model_label,
        "predicted_direction": predicted_direction,
        "model_threshold": round(float(model_threshold), 8),
        "display_down_threshold": round(float(display_down_threshold), 8),
        "display_up_threshold": round(float(display_up_threshold), 8),
        "actual_price": pd.NA,
        "actual_change": pd.NA,
        "actual_direction": pd.NA,
        "is_correct": pd.NA,
        "status": "pending",
        "resolved_at": pd.NaT,
    }

    action = "added"
    if not history_df.empty and existing_mask.any():
        idx = history_df.index[existing_mask][0]
        record["prediction_created_at"] = history_df.at[idx, "prediction_created_at"]
        record["actual_price"] = history_df.at[idx, "actual_price"]
        record["actual_change"] = history_df.at[idx, "actual_change"]
        record["actual_direction"] = history_df.at[idx, "actual_direction"]
        record["is_correct"] = history_df.at[idx, "is_correct"]
        record["status"] = history_df.at[idx, "status"] if pd.notna(history_df.at[idx, "status"]) else "pending"
        record["resolved_at"] = history_df.at[idx, "resolved_at"]

        for key, value in record.items():
            history_df.at[idx, key] = value
        action = "updated"
    else:
        record_df = pd.DataFrame([record], columns=HISTORY_COLUMNS)
        if history_df.empty:
            history_df = record_df.copy()
        else:
            history_df = pd.concat([history_df[HISTORY_COLUMNS], record_df], ignore_index=True)

    resolved_now = 0
    if raw_df is not None and not raw_df.empty:
        history_df, resolved_now = _resolve_history_rows(history_df, raw_df=raw_df, symbol=symbol)

    _write_history(history_df)

    return {
        "action": action,
        "resolved_now": resolved_now,
        "path": str(get_prediction_history_path()),
        "prediction_key": prediction_key,
    }


def load_prediction_history(symbol: str | None = None, limit: int | None = None) -> pd.DataFrame:
    history_df = _read_history()
    if history_df.empty:
        return history_df

    if symbol:
        history_df = history_df[history_df["symbol"] == symbol.upper()].copy()

    history_df = history_df.sort_values(by=["market_datetime", "symbol"], ascending=[False, True]).reset_index(drop=True)
    if limit is not None:
        history_df = history_df.head(limit).copy()
    return history_df


def _display_actual_direction(value: Any, status: str) -> str:
    raw = str(value).strip().upper() if pd.notna(value) else ""
    if status == "pending":
        return "Ще невідомо"
    if raw == "UP":
        return "Вгору"
    if raw == "DOWN":
        return "Вниз"
    if raw == "FLAT":
        return "Без вираженого руху"
    return "Ще невідомо"


def _display_match_result(value: Any, predicted_direction: str, status: str) -> str:
    predicted = str(predicted_direction or "").upper()
    if status == "pending":
        return "Ще невідомо"
    if predicted == "NEUTRAL":
        return "Не оцінюється"
    if pd.isna(value):
        return "Не оцінюється"
    return {True: "Так", False: "Ні"}.get(value, "Не оцінюється")


def _display_status(value: Any) -> str:
    return {"pending": "Очікує факт", "resolved": "Результат відомий"}.get(str(value or "").strip().lower(), "—")


def build_prediction_history_table(history_df: pd.DataFrame, limit: int = 20) -> pd.DataFrame:
    if history_df.empty:
        return pd.DataFrame()

    view_df = history_df.head(limit).copy()
    view_df["market_datetime"] = pd.to_datetime(view_df["market_datetime"], errors="coerce").dt.strftime("%d.%m.%Y %H:%M")
    view_df["target_datetime"] = pd.to_datetime(view_df["target_datetime"], errors="coerce").dt.strftime("%d.%m.%Y %H:%M")
    view_df["prob_up"] = pd.to_numeric(view_df["prob_up"], errors="coerce").map(lambda x: f"{x:.2%}" if pd.notna(x) else "—")
    view_df["prob_down"] = pd.to_numeric(view_df["prob_down"], errors="coerce").map(lambda x: f"{x:.2%}" if pd.notna(x) else "—")
    view_df["actual_change"] = pd.to_numeric(view_df["actual_change"], errors="coerce").map(lambda x: f"{x:.2%}" if pd.notna(x) else "—")
    view_df["actual_direction"] = [
        _display_actual_direction(direction, status)
        for direction, status in zip(view_df["actual_direction"], view_df["status"], strict=False)
    ]
    view_df["is_correct"] = [
        _display_match_result(match, predicted_direction, status)
        for match, predicted_direction, status in zip(
            view_df["is_correct"],
            view_df["predicted_direction"],
            view_df["status"],
            strict=False,
        )
    ]
    view_df["status"] = view_df["status"].map(_display_status)

    renamed = view_df[
        [
            "market_datetime",
            "target_datetime",
            "price_at_prediction",
            "prob_up",
            "prob_down",
            "model_label",
            "actual_direction",
            "actual_change",
            "is_correct",
            "status",
        ]
    ].rename(
        columns={
            "market_datetime": "Дата прогнозу",
            "target_datetime": "Дата перевірки",
            "price_at_prediction": "Ціна на момент прогнозу",
            "prob_up": "Ймовірність зростання",
            "prob_down": "Ймовірність зниження",
            "model_label": "Оцінка моделі",
            "actual_direction": "Фактичний напрямок",
            "actual_change": "Фактична зміна",
            "is_correct": "Збіг з фактом",
            "status": "Статус",
        }
    )

    return renamed


def summarize_prediction_history(history_df: pd.DataFrame) -> dict[str, Any]:
    if history_df.empty:
        return {
            "total": 0,
            "pending": 0,
            "resolved": 0,
            "accuracy": None,
        }

    total = int(len(history_df))
    pending = int(history_df["status"].fillna("pending").eq("pending").sum())
    resolved_df = history_df[history_df["status"].eq("resolved")].copy()
    resolved = int(len(resolved_df))

    scored = resolved_df[resolved_df["is_correct"].isin([True, False])].copy()
    accuracy = None
    if not scored.empty:
        accuracy = float(scored["is_correct"].astype(bool).mean())

    return {
        "total": total,
        "pending": pending,
        "resolved": resolved,
        "accuracy": accuracy,
    }
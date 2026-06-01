import argparse
import json

import pandas as pd
from joblib import load

from config import PAIR_META, model_dir, raw_path
from feature_explainability import build_console_contributors, build_explainability_payload
from features import compute_inference_features


def resolve_prediction_label(prob_up: float, down_threshold: float, up_threshold: float) -> str:
    if prob_up >= up_threshold:
        return "ЗРОСТАННЯ"
    if prob_up <= down_threshold:
        return "ЗНИЖЕННЯ"
    return "НЕЙТРАЛЬНО / НЕДОСТАТНЬО ВИРАЖЕНИЙ СЦЕНАРІЙ"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", type=str, default="BTCUSDT")
    args = parser.parse_args()

    symbol = args.symbol.upper()
    model_folder = model_dir(symbol)
    raw_file = raw_path(symbol)

    raw_df = pd.read_csv(raw_file)
    raw_df["datetime"] = pd.to_datetime(raw_df["datetime"])

    inference_df = compute_inference_features(raw_df)
    if inference_df.empty:
        raise ValueError(f"Недостатньо даних для інференсу по {symbol}")

    with open(model_folder / "catboost_feature_columns.json", "r", encoding="utf-8") as f:
        feature_columns = json.load(f)

    with open(model_folder / "catboost_config.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    model = load(model_folder / "catboost_model.joblib")

    latest_row = inference_df.iloc[-1]
    latest_market_row = raw_df.iloc[-1]

    X_latest = pd.DataFrame([latest_row[feature_columns].to_dict()])
    probability = model.predict_proba(X_latest)[0]

    prob_down = float(probability[0])
    prob_up = float(probability[1])

    label = resolve_prediction_label(
        prob_up=prob_up,
        down_threshold=float(config["display_down_threshold"]),
        up_threshold=float(config["display_up_threshold"]),
    )

    explainability_payload = build_explainability_payload(
        model=model,
        feature_columns=feature_columns,
        latest_feature_row=latest_row,
        top_n_global=8,
        top_n_local=5,
    )

    print("Пара:", PAIR_META[symbol]["label"])
    print("Остання ринкова дата:", pd.to_datetime(latest_market_row["datetime"]))
    print("Остання дата моделі:", pd.to_datetime(latest_row["datetime"]))
    print("Поточна ціна:", float(latest_market_row["close"]))
    print(f"Ймовірність зниження: {prob_down:.4f}")
    print(f"Ймовірність зростання: {prob_up:.4f}")
    print("Аналітична оцінка моделі:", label)

    if explainability_payload["status"] == "ok":
        summary = explainability_payload.get("summary", {})
        print("Найважливіша глобальна ознака:", summary.get("top_global_feature") or "—")
        print("Найсильніший локальний фактор зростання:", summary.get("strongest_up") or "—")
        print("Найсильніший локальний фактор зниження:", summary.get("strongest_down") or "—")
        console_lines = build_console_contributors(explainability_payload["local_table"], limit=5)
        if console_lines:
            print("Поточні ключові фактори прогнозу:")
            for line in console_lines:
                print(line)
    else:
        print("Explainability:", explainability_payload["message"])

    print("Примітка: результат призначений для аналітичного моніторингу та не є інвестиційною рекомендацією.")


if __name__ == "__main__":
    main()
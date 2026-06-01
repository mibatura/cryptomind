import argparse
import json

import pandas as pd
from catboost import CatBoostClassifier
from joblib import dump
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from config import (
    CATBOOST_PARAMS,
    SYMBOLS,
    backtest_summary_path,
    feature_path,
    get_threshold_profile,
    model_dir,
    resolve_display_thresholds,
)
from features import FEATURE_COLUMNS


def load_threshold_profile_for_symbol(symbol: str) -> dict:
    default_profile = get_threshold_profile(symbol)
    summary_path = backtest_summary_path(symbol)

    if not summary_path.exists():
        return {
            **default_profile,
            "threshold_source": "default_config",
        }

    try:
        summary_df = pd.read_csv(summary_path)
    except Exception:
        return {
            **default_profile,
            "threshold_source": "default_config",
        }

    if summary_df.empty or "threshold" not in summary_df.columns:
        return {
            **default_profile,
            "threshold_source": "default_config",
        }

    if {"f1_score_class_1", "accuracy"}.issubset(summary_df.columns):
        summary_df = summary_df.sort_values(
            by=["f1_score_class_1", "accuracy"],
            ascending=False,
        ).reset_index(drop=True)

    selected_threshold = float(summary_df.iloc[0]["threshold"])
    display_down_threshold, display_up_threshold = resolve_display_thresholds(selected_threshold)

    return {
        "model_threshold": round(selected_threshold, 4),
        "display_down_threshold": display_down_threshold,
        "display_up_threshold": display_up_threshold,
        "threshold_source": "backtest_summary",
    }


def train_one_symbol(symbol: str) -> dict:
    path = feature_path(symbol)
    if not path.exists():
        raise FileNotFoundError(f"Не найден файл признаков: {path}")

    df = pd.read_csv(path)
    threshold_profile = load_threshold_profile_for_symbol(symbol)

    X = df[FEATURE_COLUMNS]
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        shuffle=False,
    )

    print(f"\n=== {symbol} ===")
    print("Train size:", len(X_train))
    print("Test size:", len(X_test))
    print("Threshold source:", threshold_profile["threshold_source"])
    print("Model threshold:", threshold_profile["model_threshold"])
    print(
        "Display thresholds:",
        f"{threshold_profile['display_down_threshold']:.2f} / {threshold_profile['display_up_threshold']:.2f}",
    )
    print("\nTrain target distribution:")
    print(y_train.value_counts(normalize=True).sort_index())
    print("\nTest target distribution:")
    print(y_test.value_counts(normalize=True).sort_index())

    model = CatBoostClassifier(**CATBOOST_PARAMS)
    model.fit(X_train, y_train)

    proba = model.predict_proba(X_test)[:, 1]
    y_pred = (proba >= threshold_profile["model_threshold"]).astype(int)

    acc = accuracy_score(y_test, y_pred)

    print("\n=== CatBoost ===")
    print("Threshold:", threshold_profile["model_threshold"])
    print("Accuracy:", acc)
    print("\nConfusion matrix:")
    print(confusion_matrix(y_test, y_pred))
    print("\nClassification report:")
    print(classification_report(y_test, y_pred, zero_division=0))

    target_dir = model_dir(symbol)
    dump(model, target_dir / "catboost_model.joblib")

    with open(target_dir / "catboost_feature_columns.json", "w", encoding="utf-8") as f:
        json.dump(FEATURE_COLUMNS, f, ensure_ascii=False, indent=2)

    with open(target_dir / "catboost_config.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "symbol": symbol,
                "model_name": "CatBoostClassifier",
                "model_threshold": threshold_profile["model_threshold"],
                "display_down_threshold": threshold_profile["display_down_threshold"],
                "display_up_threshold": threshold_profile["display_up_threshold"],
                "threshold_source": threshold_profile["threshold_source"],
                **CATBOOST_PARAMS,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    return {
        "symbol": symbol,
        "accuracy": acc,
        "model_threshold": threshold_profile["model_threshold"],
        "display_down_threshold": threshold_profile["display_down_threshold"],
        "display_up_threshold": threshold_profile["display_up_threshold"],
        "threshold_source": threshold_profile["threshold_source"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", type=str, default="ALL", help="Например BTCUSDT или ALL")
    args = parser.parse_args()

    if args.symbol == "ALL":
        symbols = SYMBOLS
    else:
        symbols = [args.symbol.upper()]

    results = []
    for symbol in symbols:
        results.append(train_one_symbol(symbol))

    print("\n=== Итог ===")
    print(pd.DataFrame(results))


if __name__ == "__main__":
    main()

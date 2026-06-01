import argparse

import pandas as pd
from catboost import CatBoostClassifier
from sklearn.metrics import accuracy_score, f1_score

from config import (
    BACKTEST_STEP,
    BACKTEST_TEST_WINDOW,
    BACKTEST_THRESHOLD_CANDIDATES,
    BACKTEST_TRAIN_WINDOW,
    CATBOOST_PARAMS,
    SYMBOLS,
    backtest_detailed_path,
    backtest_summary_path,
    feature_path,
)
from features import FEATURE_COLUMNS


def run_backtest_for_threshold(
    df: pd.DataFrame,
    threshold: float,
    train_window: int,
    test_window: int,
    step: int,
) -> pd.DataFrame:
    X = df[FEATURE_COLUMNS]
    y = df["target"]

    results = []
    start = 0
    split_number = 1

    while start + train_window + test_window <= len(df):
        train_start = start
        train_end = start + train_window
        test_end = train_end + test_window

        X_train = X.iloc[train_start:train_end]
        y_train = y.iloc[train_start:train_end]

        X_test = X.iloc[train_end:test_end]
        y_test = y.iloc[train_end:test_end]

        model = CatBoostClassifier(**CATBOOST_PARAMS)
        model.fit(X_train, y_train)

        proba = model.predict_proba(X_test)[:, 1]
        y_pred = (proba >= threshold).astype(int)

        results.append(
            {
                "threshold": threshold,
                "split": split_number,
                "train_start": train_start,
                "train_end": train_end,
                "test_end": test_end,
                "train_window": train_window,
                "test_window": test_window,
                "step": step,
                "accuracy": accuracy_score(y_test, y_pred),
                "f1_score_class_1": f1_score(y_test, y_pred, zero_division=0),
            }
        )

        start += step
        split_number += 1

    return pd.DataFrame(results)


def build_summary(final_df: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    summary_df = (
        final_df.groupby("threshold", as_index=False)[["accuracy", "f1_score_class_1"]]
        .mean()
        .sort_values(by=["f1_score_class_1", "accuracy"], ascending=False)
        .reset_index(drop=True)
    )

    best_threshold = float(summary_df.iloc[0]["threshold"])
    summary_df["is_selected"] = summary_df["threshold"].eq(best_threshold)
    return summary_df, best_threshold


def backtest_symbol(
    symbol: str,
    train_window: int,
    test_window: int,
    step: int,
    thresholds: list[float],
) -> dict:
    df = pd.read_csv(feature_path(symbol))

    if len(df) < train_window + test_window:
        raise ValueError(
            f"Недостатньо даних для backtest по {symbol}: потрібно щонайменше {train_window + test_window} рядків, отримано {len(df)}"
        )

    all_results = []
    for threshold in thresholds:
        result_df = run_backtest_for_threshold(
            df=df,
            threshold=threshold,
            train_window=train_window,
            test_window=test_window,
            step=step,
        )
        all_results.append(result_df)

    final_df = pd.concat(all_results, ignore_index=True)
    summary_df, best_threshold = build_summary(final_df)
    summary_df["train_window"] = train_window
    summary_df["test_window"] = test_window
    summary_df["step"] = step

    final_df.to_csv(backtest_detailed_path(symbol), index=False)
    summary_df.to_csv(backtest_summary_path(symbol), index=False)

    print(f"\n=== {symbol} ===")
    print(
        f"Backtest settings -> train_window={train_window}, test_window={test_window}, step={step}, thresholds={thresholds}"
    )
    print(summary_df)
    print(f"Рекомендований threshold: {best_threshold:.2f}")

    return {
        "symbol": symbol,
        "best_threshold": best_threshold,
        "train_window": train_window,
        "test_window": test_window,
        "step": step,
    }


def parse_thresholds(raw_thresholds: str | None) -> list[float]:
    if not raw_thresholds:
        return [float(value) for value in BACKTEST_THRESHOLD_CANDIDATES]

    values: list[float] = []
    for item in raw_thresholds.split(","):
        item = item.strip()
        if not item:
            continue
        values.append(round(float(item), 4))

    if not values:
        raise ValueError("Список thresholds вийшов порожнім")

    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", type=str, default="ALL")
    parser.add_argument("--train-window", type=int, default=BACKTEST_TRAIN_WINDOW)
    parser.add_argument("--test-window", type=int, default=BACKTEST_TEST_WINDOW)
    parser.add_argument("--step", type=int, default=BACKTEST_STEP)
    parser.add_argument(
        "--thresholds",
        type=str,
        default=None,
        help="Наприклад: 0.40,0.45,0.50,0.55,0.60",
    )
    args = parser.parse_args()

    thresholds = parse_thresholds(args.thresholds)

    if args.symbol == "ALL":
        symbols = SYMBOLS
    else:
        symbols = [args.symbol.upper()]

    results = []
    for symbol in symbols:
        results.append(
            backtest_symbol(
                symbol=symbol,
                train_window=args.train_window,
                test_window=args.test_window,
                step=args.step,
                thresholds=thresholds,
            )
        )

    print("\n=== Обрані thresholds ===")
    print(pd.DataFrame(results))


if __name__ == "__main__":
    main()

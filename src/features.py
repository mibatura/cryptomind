import numpy as np
import pandas as pd

from config import HORIZON_HOURS, SYMBOLS, feature_path, raw_path


FEATURE_COLUMNS = [
    "return_1h",
    "return_3h",
    "return_6h",
    "return_12h",
    "return_24h",
    "return_48h",
    "return_72h",
    "price_vs_sma_10",
    "price_vs_sma_24",
    "price_vs_sma_72",
    "price_vs_ema_10",
    "price_vs_ema_24",
    "price_vs_ema_72",
    "ema_ratio_10_24",
    "ema_ratio_24_72",
    "rsi_14",
    "macd",
    "macd_signal",
    "macd_hist",
    "macd_hist_change",
    "volatility_6h",
    "volatility_24h",
    "volatility_72h",
    "bb_width_20",
    "price_vs_bb_upper",
    "price_vs_bb_lower",
    "price_zscore_20",
    "dist_to_max_24",
    "dist_to_min_24",
    "dist_to_max_72",
    "dist_to_min_72",
    "volume_change_1h",
    "volume_change_24h",
    "volume_vs_sma_24",
    "volume_vs_sma_72",
    "volume_zscore_24",
    "lag_return_1",
    "lag_return_2",
    "lag_return_3",
    "lag_return_6",
    "lag_return_12",
    "hour_sin",
    "hour_cos",
    "dow_sin",
    "dow_cos",
]


def compute_rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def _build_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["datetime"] = pd.to_datetime(df["datetime"])
    df["price"] = df["close"]

    # Доходности
    df["return_1h"] = df["price"].pct_change()
    df["return_3h"] = df["price"].pct_change(periods=3)
    df["return_6h"] = df["price"].pct_change(periods=6)
    df["return_12h"] = df["price"].pct_change(periods=12)
    df["return_24h"] = df["price"].pct_change(periods=24)
    df["return_48h"] = df["price"].pct_change(periods=48)
    df["return_72h"] = df["price"].pct_change(periods=72)

    # Скользящие
    df["sma_10"] = df["price"].rolling(window=10).mean()
    df["sma_24"] = df["price"].rolling(window=24).mean()
    df["sma_72"] = df["price"].rolling(window=72).mean()

    df["ema_10"] = df["price"].ewm(span=10, adjust=False).mean()
    df["ema_24"] = df["price"].ewm(span=24, adjust=False).mean()
    df["ema_72"] = df["price"].ewm(span=72, adjust=False).mean()

    # Положение цены
    df["price_vs_sma_10"] = (df["price"] - df["sma_10"]) / df["sma_10"]
    df["price_vs_sma_24"] = (df["price"] - df["sma_24"]) / df["sma_24"]
    df["price_vs_sma_72"] = (df["price"] - df["sma_72"]) / df["sma_72"]

    df["price_vs_ema_10"] = (df["price"] - df["ema_10"]) / df["ema_10"]
    df["price_vs_ema_24"] = (df["price"] - df["ema_24"]) / df["ema_24"]
    df["price_vs_ema_72"] = (df["price"] - df["ema_72"]) / df["ema_72"]

    df["ema_ratio_10_24"] = (df["ema_10"] / df["ema_24"]) - 1
    df["ema_ratio_24_72"] = (df["ema_24"] / df["ema_72"]) - 1

    # RSI
    df["rsi_14"] = compute_rsi(df["price"], period=14)

    # MACD
    ema_12 = df["price"].ewm(span=12, adjust=False).mean()
    ema_26 = df["price"].ewm(span=26, adjust=False).mean()
    df["macd"] = ema_12 - ema_26
    df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
    df["macd_hist"] = df["macd"] - df["macd_signal"]
    df["macd_hist_change"] = df["macd_hist"].diff()

    # Волатильность
    df["volatility_6h"] = df["return_1h"].rolling(window=6).std()
    df["volatility_24h"] = df["return_1h"].rolling(window=24).std()
    df["volatility_72h"] = df["return_1h"].rolling(window=72).std()

    # Bollinger Bands
    df["bb_mid_20"] = df["price"].rolling(window=20).mean()
    df["bb_std_20"] = df["price"].rolling(window=20).std()
    df["bb_upper_20"] = df["bb_mid_20"] + 2 * df["bb_std_20"]
    df["bb_lower_20"] = df["bb_mid_20"] - 2 * df["bb_std_20"]

    df["bb_width_20"] = (df["bb_upper_20"] - df["bb_lower_20"]) / df["bb_mid_20"]
    df["price_vs_bb_upper"] = (df["price"] - df["bb_upper_20"]) / df["bb_upper_20"]
    df["price_vs_bb_lower"] = (df["price"] - df["bb_lower_20"]) / df["bb_lower_20"]
    df["price_zscore_20"] = (df["price"] - df["bb_mid_20"]) / df["bb_std_20"]

    # Max/min
    df["rolling_max_24"] = df["price"].rolling(window=24).max()
    df["rolling_min_24"] = df["price"].rolling(window=24).min()
    df["rolling_max_72"] = df["price"].rolling(window=72).max()
    df["rolling_min_72"] = df["price"].rolling(window=72).min()

    df["dist_to_max_24"] = (df["price"] - df["rolling_max_24"]) / df["rolling_max_24"]
    df["dist_to_min_24"] = (df["price"] - df["rolling_min_24"]) / df["rolling_min_24"]
    df["dist_to_max_72"] = (df["price"] - df["rolling_max_72"]) / df["rolling_max_72"]
    df["dist_to_min_72"] = (df["price"] - df["rolling_min_72"]) / df["rolling_min_72"]

    # Объём
    df["volume_change_1h"] = df["volume"].pct_change()
    df["volume_change_24h"] = df["volume"].pct_change(periods=24)

    df["volume_sma_24"] = df["volume"].rolling(window=24).mean()
    df["volume_sma_72"] = df["volume"].rolling(window=72).mean()

    df["volume_vs_sma_24"] = (df["volume"] - df["volume_sma_24"]) / df["volume_sma_24"]
    df["volume_vs_sma_72"] = (df["volume"] - df["volume_sma_72"]) / df["volume_sma_72"]

    df["volume_std_24"] = df["volume"].rolling(window=24).std()
    df["volume_zscore_24"] = (df["volume"] - df["volume_sma_24"]) / df["volume_std_24"]

    # Лаги
    df["lag_return_1"] = df["return_1h"].shift(1)
    df["lag_return_2"] = df["return_1h"].shift(2)
    df["lag_return_3"] = df["return_1h"].shift(3)
    df["lag_return_6"] = df["return_1h"].shift(6)
    df["lag_return_12"] = df["return_1h"].shift(12)

    # Сезонность
    df["hour"] = df["datetime"].dt.hour
    df["day_of_week"] = df["datetime"].dt.dayofweek

    df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
    df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
    df["dow_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
    df["dow_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)

    df = df.replace([np.inf, -np.inf], np.nan)
    return df


def compute_features(df: pd.DataFrame, horizon_hours: int) -> pd.DataFrame:
    """
    Training/features dataset:
    содержит target, поэтому последние horizon_hours строк отбрасываются.
    """
    df = _build_feature_frame(df)

    df["future_price"] = df["price"].shift(-horizon_hours)
    df["target"] = (df["future_price"] > df["price"]).astype(int)

    required_columns = FEATURE_COLUMNS + ["target"]
    df = df.dropna(subset=required_columns).reset_index(drop=True)
    return df


def compute_inference_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Inference dataset:
    без target и без отбрасывания последних horizon_hours строк.
    Используется для прогноза по самой свежей доступной свече.
    """
    df = _build_feature_frame(df)
    df = df.dropna(subset=FEATURE_COLUMNS).reset_index(drop=True)
    return df


def build_features_for_symbol(symbol: str) -> pd.DataFrame:
    path = raw_path(symbol)
    if not path.exists():
        raise FileNotFoundError(f"Не найден сырой датасет для {symbol}: {path}")

    df = pd.read_csv(path)
    df["datetime"] = pd.to_datetime(df["datetime"])

    featured_df = compute_features(df, horizon_hours=HORIZON_HOURS)
    featured_df.to_csv(feature_path(symbol), index=False)
    return featured_df


def build_inference_features_for_symbol(symbol: str) -> pd.DataFrame:
    path = raw_path(symbol)
    if not path.exists():
        raise FileNotFoundError(f"Не найден сырой датасет для {symbol}: {path}")

    df = pd.read_csv(path)
    df["datetime"] = pd.to_datetime(df["datetime"])
    return compute_inference_features(df)


def build_features_for_all_symbols() -> None:
    for symbol in SYMBOLS:
        print(f"\n=== Признаки для {symbol} ===")
        featured_df = build_features_for_symbol(symbol)
        print("Строк:", len(featured_df))
        print("Сохранено:", feature_path(symbol))


if __name__ == "__main__":
    build_features_for_all_symbols()
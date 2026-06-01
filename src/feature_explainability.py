from typing import Any

import pandas as pd
from catboost import Pool


FEATURE_LABELS = {
    "return_1h": "Зміна ціни за 1h",
    "return_3h": "Зміна ціни за 3h",
    "return_6h": "Зміна ціни за 6h",
    "return_12h": "Зміна ціни за 12h",
    "return_24h": "Зміна ціни за 24h",
    "return_48h": "Зміна ціни за 48h",
    "return_72h": "Зміна ціни за 72h",
    "price_vs_sma_10": "Відхилення ціни від SMA10",
    "price_vs_sma_24": "Відхилення ціни від SMA24",
    "price_vs_sma_72": "Відхилення ціни від SMA72",
    "price_vs_ema_10": "Відхилення ціни від EMA10",
    "price_vs_ema_24": "Відхилення ціни від EMA24",
    "price_vs_ema_72": "Відхилення ціни від EMA72",
    "ema_ratio_10_24": "Співвідношення EMA10 / EMA24",
    "ema_ratio_24_72": "Співвідношення EMA24 / EMA72",
    "rsi_14": "RSI (14)",
    "macd": "MACD",
    "macd_signal": "Сигнальна лінія MACD",
    "macd_hist": "Різниця MACD і сигнальної лінії",
    "macd_hist_change": "Зміна різниці MACD",
    "volatility_6h": "Волатильність за 6h",
    "volatility_24h": "Волатильність за 24h",
    "volatility_72h": "Волатильність за 72h",
    "bb_width_20": "Ширина смуг Боллінджера (20)",
    "price_vs_bb_upper": "Відхилення ціни від верхньої смуги Боллінджера",
    "price_vs_bb_lower": "Відхилення ціни від нижньої смуги Боллінджера",
    "price_zscore_20": "Наскільки ціна відхилена від середнього за 20 свічок",
    "dist_to_max_24": "Відстань до максимуму за 24h",
    "dist_to_min_24": "Відстань до мінімуму за 24h",
    "dist_to_max_72": "Відстань до максимуму за 72h",
    "dist_to_min_72": "Відстань до мінімуму за 72h",
    "volume_change_1h": "Зміна обсягу за 1h",
    "volume_change_24h": "Зміна обсягу за 24h",
    "volume_vs_sma_24": "Обсяг відносно середнього за 24h",
    "volume_vs_sma_72": "Обсяг відносно середнього за 72h",
    "volume_zscore_24": "Наскільки обсяг відхилений від норми за 24h",
    "lag_return_1": "Попередня зміна ціни (1 свічка тому)",
    "lag_return_2": "Попередня зміна ціни (2 свічки тому)",
    "lag_return_3": "Попередня зміна ціни (3 свічки тому)",
    "lag_return_6": "Попередня зміна ціни (6 свічок тому)",
    "lag_return_12": "Попередня зміна ціни (12 свічок тому)",
    "hour_sin": "Цикл години доби",
    "hour_cos": "Цикл години доби (додаткова координата)",
    "dow_sin": "Цикл дня тижня",
    "dow_cos": "Цикл дня тижня (додаткова координата)",
}

FEATURE_HELP_TEXTS = {
    "Ширина смуг Боллінджера (20)": "Показує, наскільки зараз широкий ціновий діапазон. Чим ширше смуги, тим вища поточна волатильність.",
    "Обсяг відносно середнього за 24h": "Порівнює поточний обсяг із середнім обсягом за останні 24 години. Вище нуля — активність вища за норму, нижче — слабша.",
    "Обсяг відносно середнього за 72h": "Порівнює поточний обсяг із середнім за 72 години, щоб оцінити, чи є ринок активнішим за довший локальний фон.",
    "Цикл дня тижня": "Технічний спосіб передати моделі календарний ефект дня тижня. Це не індикатор для ручного трейдингу, а службова ознака моделі.",
    "Цикл дня тижня (додаткова координата)": "Друга координата для того самого календарного циклу дня тижня. Разом із попередньою ознакою допомагає моделі враховувати сезонність.",
    "Цикл години доби": "Технічна ознака, яка допомагає моделі враховувати типову поведінку ринку в різні години доби.",
    "Цикл години доби (додаткова координата)": "Друга координата для циклу години доби. Потрібна моделі для коректного опису циклічності часу.",
    "RSI (14)": "Індикатор відносної сили руху ціни за 14 періодів. Допомагає бачити перегріті або ослаблені ділянки ринку.",
    "MACD": "Індикатор імпульсу, який порівнює швидшу й повільнішу експоненційні середні.",
    "Сигнальна лінія MACD": "Згладжена лінія MACD. Використовується для оцінки зміни імпульсу.",
    "Відхилення ціни від EMA24": "Показує, наскільки поточна ціна вища або нижча за експоненційну середню за 24 години.",
    "Відхилення ціни від EMA72": "Показує, наскільки ціна відхилилася від довшого згладженого тренду за 72 години.",
    "Відхилення ціни від SMA24": "Порівнює поточну ціну із середньою ціною за 24 години.",
    "Відстань до максимуму за 72h": "Показує, наскільки поточна ціна далека від локального максимуму за останні 72 години.",
    "Відстань до мінімуму за 72h": "Показує, наскільки поточна ціна далека від локального мінімуму за останні 72 години.",
}


def _safe_float(value: Any) -> float | None:
    try:
        if pd.isna(value):
            return None
        return float(value)
    except Exception:
        return None


def _format_feature_value(value: Any) -> str:
    numeric = _safe_float(value)
    if numeric is None:
        return "—"
    abs_value = abs(numeric)
    if abs_value >= 1000:
        return f"{numeric:,.2f}"
    if abs_value >= 1:
        return f"{numeric:.4f}"
    return f"{numeric:.6f}"


def _feature_label(feature_name: str) -> str:
    return FEATURE_LABELS.get(feature_name, feature_name)


def build_global_importance_table(model: Any, feature_columns: list[str], top_n: int = 10) -> pd.DataFrame:
    importances = model.get_feature_importance()
    table = pd.DataFrame(
        {
            "feature": feature_columns,
            "feature_label": [_feature_label(feature) for feature in feature_columns],
            "importance": importances,
        }
    )
    table["importance"] = pd.to_numeric(table["importance"], errors="coerce").fillna(0.0)
    total_importance = float(table["importance"].sum())
    if total_importance > 0:
        table["share"] = table["importance"] / total_importance
    else:
        table["share"] = 0.0

    table = table.sort_values(by="importance", ascending=False).reset_index(drop=True)
    return table.head(top_n).copy()


def build_local_contribution_table(
    model: Any,
    feature_columns: list[str],
    latest_feature_row: pd.Series,
    top_n: int = 8,
) -> pd.DataFrame:
    latest_input = pd.DataFrame([{feature: latest_feature_row[feature] for feature in feature_columns}])
    shap_values = model.get_feature_importance(Pool(latest_input), type="ShapValues")

    if len(shap_values.shape) != 2 or shap_values.shape[1] != len(feature_columns) + 1:
        return pd.DataFrame()

    feature_shap = shap_values[0, :-1]
    table = pd.DataFrame(
        {
            "feature": feature_columns,
            "feature_label": [_feature_label(feature) for feature in feature_columns],
            "feature_value": [latest_feature_row[feature] for feature in feature_columns],
            "feature_value_display": [_format_feature_value(latest_feature_row[feature]) for feature in feature_columns],
            "contribution": feature_shap,
        }
    )
    table["contribution"] = pd.to_numeric(table["contribution"], errors="coerce").fillna(0.0)
    table["abs_contribution"] = table["contribution"].abs()
    table["effect"] = table["contribution"].apply(
        lambda value: "Підсилює сценарій зростання" if value > 0 else ("Підсилює сценарій зниження" if value < 0 else "Нейтрально")
    )
    table = table.sort_values(by="abs_contribution", ascending=False).reset_index(drop=True)
    return table.head(top_n).copy()


def build_explainability_payload(
    model: Any,
    feature_columns: list[str],
    latest_feature_row: pd.Series,
    top_n_global: int = 10,
    top_n_local: int = 8,
) -> dict[str, Any]:
    try:
        global_table = build_global_importance_table(model, feature_columns, top_n=top_n_global)
        local_table = build_local_contribution_table(
            model=model,
            feature_columns=feature_columns,
            latest_feature_row=latest_feature_row,
            top_n=top_n_local,
        )
    except Exception as exc:
        return {
            "status": "error",
            "message": f"Не вдалося побудувати explainability-блок: {exc}",
            "global_table": pd.DataFrame(),
            "local_table": pd.DataFrame(),
        }

    top_global_feature = None
    if not global_table.empty:
        top_global_feature = str(global_table.iloc[0]["feature_label"])

    strongest_up = None
    positive_rows = local_table[local_table["contribution"] > 0]
    if not positive_rows.empty:
        strongest_up = str(positive_rows.iloc[0]["feature_label"])

    strongest_down = None
    negative_rows = local_table[local_table["contribution"] < 0]
    if not negative_rows.empty:
        strongest_down = str(negative_rows.iloc[0]["feature_label"])

    return {
        "status": "ok",
        "message": "Explainability-блок побудовано успішно.",
        "global_table": global_table,
        "local_table": local_table,
        "summary": {
            "top_global_feature": top_global_feature,
            "strongest_up": strongest_up,
            "strongest_down": strongest_down,
        },
    }


def build_global_importance_view(global_table: pd.DataFrame) -> pd.DataFrame:
    if global_table.empty:
        return pd.DataFrame()

    view_df = global_table.copy()
    view_df["importance"] = view_df["importance"].map(lambda value: round(float(value), 4))
    view_df["share"] = view_df["share"].map(lambda value: f"{float(value):.2%}")

    return view_df[["feature_label", "importance", "share"]].rename(
        columns={
            "feature_label": "Ознака",
            "importance": "Глобальна важливість",
            "share": "Частка",
        }
    )


def build_local_explanation_view(local_table: pd.DataFrame) -> pd.DataFrame:
    if local_table.empty:
        return pd.DataFrame()

    view_df = local_table.copy()
    view_df["contribution"] = view_df["contribution"].map(lambda value: round(float(value), 5))

    return view_df[["feature_label", "feature_value_display", "contribution", "effect"]].rename(
        columns={
            "feature_label": "Ознака",
            "feature_value_display": "Значення ознаки зараз",
            "contribution": "SHAP-внесок",
            "effect": "Вплив на оцінку",
        }
    )


def build_feature_glossary_view(labels: list[str] | None = None) -> pd.DataFrame:
    glossary_items = []
    if labels is None:
        labels = list(FEATURE_HELP_TEXTS.keys())
    for label in labels:
        if label in FEATURE_HELP_TEXTS:
            glossary_items.append({"Ознака": label, "Що це означає простими словами": FEATURE_HELP_TEXTS[label]})
    return pd.DataFrame(glossary_items)


def build_console_contributors(local_table: pd.DataFrame, limit: int = 5) -> list[str]:
    if local_table.empty:
        return []

    lines: list[str] = []
    for _, row in local_table.head(limit).iterrows():
        lines.append(
            f"- {_feature_label(row['feature'])}: {row['effect']} (внесок {float(row['contribution']):+.5f}, значення {row['feature_value_display']})"
        )
    return lines
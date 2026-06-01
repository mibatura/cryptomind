import json
from typing import Any

import pandas as pd
import streamlit as st
from joblib import load

from config import GEMINI_API_KEY, PAIR_META, SYMBOLS, feature_path, model_dir, raw_path
from data_loader import update_symbol_data
from feature_explainability import build_explainability_payload, build_global_importance_view, build_local_explanation_view
from features import build_features_for_symbol, compute_inference_features
from llm_client import generate_market_brief_payload
from news_client import get_general_market_news_payload, get_pair_news_payload
from prediction_history import build_prediction_history_table, load_prediction_history, summarize_prediction_history, sync_prediction_history
from ui_components import (
    filter_chart_df,
    format_percent,
    inject_ui_theme,
    render_asset_toolbar,
    render_brief_card,
    render_builtin_chart,
    render_graph_controls,
    render_header,
    render_hero,
    render_kpi_card,
    render_model_card,
    render_news_panel,
    render_source_note,
    render_status_grid,
    render_tradingview_widget,
    resolve_prediction_state,
    t,
)


st.set_page_config(page_title="CryptoMind", layout="wide", initial_sidebar_state="collapsed")


@st.cache_data(show_spinner=False)
def load_raw_data(symbol: str) -> pd.DataFrame:
    df = pd.read_csv(raw_path(symbol))
    df["datetime"] = pd.to_datetime(df["datetime"])
    return df


@st.cache_resource(show_spinner=False)
def load_artifacts(symbol: str):
    mdl_dir = model_dir(symbol)
    with open(mdl_dir / "catboost_feature_columns.json", "r", encoding="utf-8") as f:
        feature_columns = json.load(f)
    with open(mdl_dir / "catboost_config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    model = load(mdl_dir / "catboost_model.joblib")
    return feature_columns, config, model


@st.cache_data(show_spinner=False, ttl=900)
def load_general_news_cached() -> dict:
    return get_general_market_news_payload()


@st.cache_data(show_spinner=False, ttl=900)
def load_pair_news_cached(symbol: str) -> dict:
    return get_pair_news_payload(symbol)


def get_news_status_message(scope: str, status: str, language_code: str) -> str | None:
    messages = {
        "uk": {
            "ticker": {
                "disabled": "Окремі новини по тикеру недоступні: не задано NEWSAPI_KEY.",
                "error": "Окремі новини по тикеру тимчасово недоступні через помилку зовнішнього сервісу.",
                "soft": "Для цього тикера знайдено лише слабко релевантні новини.",
                "empty": t("ticker_empty_note"),
            },
            "market": {
                "disabled": "Загальні новини ринку недоступні: не задано NEWSAPI_KEY.",
                "error": "Загальні новини ринку тимчасово недоступні через помилку зовнішнього сервісу.",
                "soft": "Показано частково релевантний загальний новинний фон.",
                "empty": t("market_news_empty"),
            },
        },
        "en": {
            "ticker": {
                "disabled": "Ticker news are unavailable: NEWSAPI_KEY is not configured.",
                "error": "Ticker news are temporarily unavailable due to an external service error.",
                "soft": "Only weakly relevant ticker news were found for this asset.",
                "empty": t("ticker_empty_note"),
            },
            "market": {
                "disabled": "General market news are unavailable: NEWSAPI_KEY is not configured.",
                "error": "General market news are temporarily unavailable due to an external service error.",
                "soft": "A partially relevant general market news set is shown.",
                "empty": t("market_news_empty"),
            },
        },
    }
    return messages.get(language_code, messages["uk"]).get(scope, {}).get(status)


def refresh_symbol_data(symbol: str) -> None:
    _, updated = update_symbol_data(symbol)
    if updated or not feature_path(symbol).exists():
        build_features_for_symbol(symbol)
    load_raw_data.clear()
    load_artifacts.clear()


def build_snapshot(latest_raw_row: pd.Series, latest_feature_row: pd.Series, prob_up: float, prob_down: float, state: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    return {
        "datetime": str(latest_feature_row["datetime"]),
        "price": round(float(latest_raw_row["close"]), 4),
        "prob_up": round(prob_up, 4),
        "prob_down": round(prob_down, 4),
        "rsi_14": round(float(latest_feature_row["rsi_14"]), 4),
        "macd": round(float(latest_feature_row["macd"]), 6),
        "return_24h": round(float(latest_feature_row["return_24h"]), 6),
        "return_72h": round(float(latest_feature_row["return_72h"]), 6),
        "volatility_24h": round(float(latest_feature_row["volatility_24h"]), 6),
        "volume_change_24h": round(float(latest_feature_row["volume_change_24h"]), 6),
        "price_vs_sma_24": round(float(latest_feature_row["price_vs_sma_24"]), 6),
        "model_label": state["label"],
        "model_summary": state["summary"],
        "is_neutral": bool(state["is_neutral"]),
        "down_threshold": round(float(config["display_down_threshold"]), 4),
        "up_threshold": round(float(config["display_up_threshold"]), 4),
    }


def get_recent_change(raw_df: pd.DataFrame, hours: int) -> float | None:
    if len(raw_df) <= hours:
        return None
    latest_price = float(raw_df.iloc[-1]["close"])
    prev_price = float(raw_df.iloc[-(hours + 1)]["close"])
    if prev_price == 0:
        return None
    return (latest_price / prev_price) - 1


def explain_state_vs_market(state: dict[str, Any], change_24h: float | None) -> str:
    if state["tone"] == "negative" and change_24h is not None and change_24h > 0:
        return t("state_vs_market_down_up")
    if state["tone"] == "positive" and change_24h is not None and change_24h < 0:
        return t("state_vs_market_up_down")
    if state["tone"] == "neutral":
        return t("state_vs_market_neutral")
    return t("state_vs_market_default")


def translate_dynamic_data(data):
    lang = st.session_state.get("language_code", "uk")
    if lang == "uk":
        return data

    trans_map = {
        # Заголовки колонок таблиц (Explainability)
        "Ознака": "Feature",
        "Глобальна важливість": "Global Importance",
        "Частка": "Share",
        "Значення ознаки зараз": "Current Feature Value",
        "Значення ознаки": "Feature Value",
        "Значення ознаки з сирими даними": "Feature Value (Raw)",
        "SHAP-внесок": "SHAP Contribution",
        "Внесок у прогноз": "SHAP Contribution",
        "Вплив на оцінку": "Impact on Assessment",

        # Заголовки колонок таблиц (History)
        "Дата прогнозу": "Prediction Date",
        "Дата перевірки": "Verification Date",
        "Ціна на момент прогнозу": "Price at Prediction",
        "Ймовірність зростання": "Growth Prob.",
        "Ймовірність зниження": "Decline Prob.",
        "Оцінка моделі": "Model Assessment",
        "Фактичний результат": "Actual Result",
        "Фактичний напрямок": "Actual Direction",
        "Фактична зміна": "Actual Change",
        "Збіг з фактом": "Outcome Match",
        "Статус": "Status",

        # Названия фичей (Ознак)
        "Волатильність за 72h": "Volatility 72h",
        "Волатильність за 24h": "Volatility 24h",
        "Волатильність за 6h": "Volatility 6h",
        "Цикл дня тижня (додаткова координата)": "Day of week cycle (aux)",
        "Цикл дня тижня": "Day of week cycle",
        "Зміна ціни за 72h": "Price change 72h",
        "Зміна ціни за 48h": "Price change 48h",
        "Зміна ціни за 24h": "Price change 24h",
        "Співвідношення EMA24 / EMA72": "EMA24 / EMA72 ratio",
        "Відстань до мінімуму за 72h": "Distance to 72h min",
        "Ширина смуг Боллінджера (20)": "Bollinger Bands width (20)",
        "Відхилення ціни від верхньої смуги Боллінджера": "Dev. from upper Bollinger Band",
        "Сигнальна лінія MACD": "MACD signal line",
        "Обсяг відносно середнього за 72h": "Volume vs 72h average",

        # Статусы и результаты
        "Нейтральний / невизначений стан": "Neutral / uncertain state",
        "Перевага сценарію зростання": "Growth scenario advantage",
        "Перевага сценарію зниження": "Decline scenario advantage",
        "Підсилює сценарій зростання": "Strengthens growth scenario",
        "Підсилює сценарій зниження": "Strengthens decline scenario",
        "Ще немає": "Pending",
        "Ще невідомо": "Unknown yet",
        "Очікує факт": "Awaiting result",
        "Не оцінюється": "Not evaluated",
        "Результат відомий": "Result known",
        "Вниз": "Down",
        "Вгору": "Up",
    }

    if isinstance(data, str):
        return trans_map.get(data, data)

    if isinstance(data, pd.DataFrame):
        res_df = data.copy()
        sorted_keys = sorted(trans_map.keys(), key=len, reverse=True)
        new_cols = []
        for c in res_df.columns:
            new_c = str(c)
            for ua in sorted_keys:
                if ua in new_c:
                    new_c = new_c.replace(ua, trans_map[ua])
            new_cols.append(new_c)
        res_df.columns = new_cols
        res_df = res_df.replace(trans_map)
        return res_df

    return data


def render_explainability_block(explainability: dict[str, Any]) -> None:
    st.markdown(f'<div class="cm-section-title" style="margin-top:6px;">{t("explain_title")}</div>', unsafe_allow_html=True)
    if explainability.get("status") != "ok":
        render_source_note(str(explainability.get("message") or t("explain_unavailable")))
        return

    summary = explainability.get("summary", {}) or {}
    cols = st.columns(3, gap="medium")

    val_global = translate_dynamic_data(str(summary.get("top_global_feature") or "—"))
    val_up = translate_dynamic_data(str(summary.get("strongest_up") or "—"))
    val_down = translate_dynamic_data(str(summary.get("strongest_down") or "—"))

    with cols[0]:
        render_kpi_card(t("top_global_feature"), val_global, t("top_global_feature_sub"), tone="neutral")
    with cols[1]:
        render_kpi_card(t("strongest_up"), val_up, t("strongest_up_sub"), tone="positive")
    with cols[2]:
        render_kpi_card(t("strongest_down"), val_down, t("strongest_down_sub"), tone="negative")

    with st.expander(t("explain_tables"), expanded=False):
        left, right = st.columns(2, gap="large")
        with left:
            st.markdown(f'<div class="cm-mini-title">{t("global_importance")}</div>', unsafe_allow_html=True)
            global_df = build_global_importance_view(explainability.get("global_table", pd.DataFrame()))
            st.dataframe(translate_dynamic_data(global_df), width="stretch")
        with right:
            st.markdown(f'<div class="cm-mini-title">{t("local_factors")}</div>', unsafe_allow_html=True)
            local_df = build_local_explanation_view(explainability.get("local_table", pd.DataFrame()))
            st.dataframe(translate_dynamic_data(local_df), width="stretch")


def render_prediction_history_block(selected_symbol: str) -> None:
    history_df = load_prediction_history(symbol=selected_symbol, limit=200)
    summary = summarize_prediction_history(history_df)
    st.markdown(f'<div class="cm-section-title" style="margin-top:6px;">{t("prediction_history")}</div>', unsafe_allow_html=True)

    cols = st.columns(4, gap="medium")
    with cols[0]:
        render_kpi_card(t("total_predictions"), str(summary["total"]), t("total_predictions_sub"), tone="neutral")
    with cols[1]:
        render_kpi_card(t("pending_predictions"), str(summary["pending"]), t("pending_predictions_sub"), tone="neutral")
    with cols[2]:
        render_kpi_card(t("resolved_predictions"), str(summary["resolved"]), t("resolved_predictions_sub"), tone="neutral")
    with cols[3]:
        render_kpi_card(t("journal_accuracy"), format_percent(summary.get("accuracy")), t("journal_accuracy_sub"), tone="positive")

    table = build_prediction_history_table(history_df, limit=20)
    if table.empty:
        render_source_note(t("history_empty"))
    else:
        st.dataframe(translate_dynamic_data(table), width="stretch")


def main() -> None:
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "light"

    active_section, theme_mode, language_code = render_header()
    inject_ui_theme(theme_mode)

    pair_labels = {PAIR_META[symbol]["label"]: symbol for symbol in SYMBOLS}
    selected_symbol, force_refresh = render_asset_toolbar(pair_labels)

    if force_refresh:
        with st.spinner(t("spinner_update")):
            refresh_symbol_data(selected_symbol)
        load_general_news_cached.clear()
        load_pair_news_cached.clear()
        st.session_state.pop(f"llm_brief_{selected_symbol}", None)

    raw_df = load_raw_data(selected_symbol)
    live_features_df = compute_inference_features(raw_df)
    feature_columns, config, model = load_artifacts(selected_symbol)

    if raw_df.empty or live_features_df.empty:
        st.error(t("insufficient_data"))
        return

    general_news_payload = load_general_news_cached()
    pair_news_payload = load_pair_news_cached(selected_symbol)
    general_news = general_news_payload.get("articles", [])
    pair_news = pair_news_payload.get("articles", [])

    latest_raw_row = raw_df.iloc[-1]
    latest_feature_row = live_features_df.iloc[-1]
    X_latest = pd.DataFrame([latest_feature_row[feature_columns].to_dict()])
    probability = model.predict_proba(X_latest)[0]
    prob_down = float(probability[0])
    prob_up = float(probability[1])

    state = resolve_prediction_state(
        prob_up=prob_up,
        down_threshold=float(config["display_down_threshold"]),
        up_threshold=float(config["display_up_threshold"]),
    )
    current_price = float(latest_raw_row["close"])
    raw_date = pd.to_datetime(latest_raw_row["datetime"]).strftime("%d.%m.%Y %H:%M")
    feature_date = pd.to_datetime(latest_feature_row["datetime"]).strftime("%d.%m.%Y %H:%M")
    change_24h = get_recent_change(raw_df, hours=24)
    change_72h = get_recent_change(raw_df, hours=72)

    sync_prediction_history(
        symbol=selected_symbol,
        market_datetime=latest_raw_row["datetime"],
        price_at_prediction=current_price,
        prob_up=prob_up,
        prob_down=prob_down,
        model_label=str(state["label"]),
        model_threshold=float(config["model_threshold"]),
        display_down_threshold=float(config["display_down_threshold"]),
        display_up_threshold=float(config["display_up_threshold"]),
        raw_df=raw_df,
    )

    snapshot = build_snapshot(latest_raw_row, latest_feature_row, prob_up, prob_down, state, config)
    explainability = build_explainability_payload(model, feature_columns, latest_feature_row, top_n_global=10, top_n_local=8)

    llm_key = f"llm_brief_{selected_symbol}_{language_code}"
    llm_notice_key = f"llm_notice_{selected_symbol}_{language_code}"
    llm_text = st.session_state.get(llm_key)

    if active_section == "analytics":
        render_hero(selected_symbol, raw_date)

        kpi_cols = st.columns(4, gap="medium")
        with kpi_cols[0]:
            render_kpi_card(t("current_price"), f"{current_price:,.4f}", t("current_price_sub"), tone="neutral")
        with kpi_cols[1]:
            render_kpi_card(t("prob_up_kpi"), f"{prob_up:.2%}", t("prob_up_kpi_sub"), tone="positive")
        with kpi_cols[2]:
            render_kpi_card(t("prob_down_kpi"), f"{prob_down:.2%}", t("prob_down_kpi_sub"), tone="negative")
        with kpi_cols[3]:
            tone = "positive" if change_24h is not None and change_24h >= 0 else "negative"
            render_kpi_card(t("change_24h"), format_percent(change_24h), t("change_24h_sub"), tone=tone)

        with st.container(key="analytics_chart_news_layout"):
            graph_col, news_col = st.columns([1.62, 0.92], gap="large")

            with graph_col:
                st.markdown(f'<div class="cm-section-title">{t("chart_title")}</div>', unsafe_allow_html=True)
                chart_mode, selected_timeframe = render_graph_controls("analytics")
                period_suffix = t("period_suffix", period=selected_timeframe) if chart_mode == "builtin" else ""

                st.markdown(
                    f'<div class="cm-graph-meta" style="margin-top:8px; margin-bottom:10px;">'
                    f'<div class="cm-muted-inline">{t("data_meta", pair=PAIR_META[selected_symbol]["label"], period=period_suffix)}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                if chart_mode == "tradingview":
                    render_tradingview_widget(selected_symbol, height=510, theme_mode=theme_mode)
                else:
                    render_builtin_chart(filter_chart_df(raw_df, selected_timeframe), theme_mode=theme_mode)

            with news_col:
                st.markdown(f'<div class="cm-section-title">{t("news_background")}</div>', unsafe_allow_html=True)

                if "analytics_news_mode" not in st.session_state:
                    st.session_state["analytics_news_mode"] = "ticker"

                news_aliases = {"Тикер": "ticker", "Ринок": "market", "Ticker": "ticker", "Market": "market"}

                if st.session_state["analytics_news_mode"] in news_aliases:
                    st.session_state["analytics_news_mode"] = news_aliases[st.session_state["analytics_news_mode"]]

                news_mode = st.segmented_control(
                    t("news_mode"),
                    options=["ticker", "market"],
                    format_func=lambda key: t("news_ticker") if key == "ticker" else t("news_market"),
                    key="analytics_news_mode",
                    label_visibility="collapsed",
                )

                if news_mode is None:
                    news_mode = st.session_state["analytics_news_mode"]

                if news_mode == "ticker":
                    empty_text = t("ticker_empty")
                    ticker_status = pair_news_payload.get("status", "empty")
                    ticker_note = get_news_status_message("ticker", ticker_status, language_code)
                    if ticker_status != "ok" and ticker_note:
                        render_source_note(ticker_note)
                    render_news_panel(pair_news, empty_text, limit=10)
                else:
                    empty_text = t("market_news_empty")
                    market_status = general_news_payload.get("status", "empty")
                    market_note = get_news_status_message("market", market_status, language_code)
                    if market_status != "ok" and market_note:
                        render_source_note(market_note)
                    render_news_panel(general_news, empty_text, limit=10)

        render_model_card(
            state=state,
            prob_up=prob_up,
            down_threshold=float(config["display_down_threshold"]),
            up_threshold=float(config["display_up_threshold"]),
            raw_date=raw_date,
            feature_date=feature_date,
            explain_text=explain_state_vs_market(state, change_24h),
        )
        render_status_grid(raw_date, feature_date, change_72h)
        render_explainability_block(explainability)

        llm_cols = st.columns([5.2, 1.2], gap="medium")
        with llm_cols[0]:
            st.markdown(f'<div class="cm-section-title" style="margin-top:6px;">{t("llm_title")}</div>', unsafe_allow_html=True)
        with llm_cols[1]:
            st.markdown(f'<div class="cm-control-label">{t("analytics_control")}</div>', unsafe_allow_html=True)
            generate_llm = st.button(
                t("update_analytics"),
                type="primary",
                key="llm_button_analytics",
                disabled=not bool(GEMINI_API_KEY),
                use_container_width=True,
            )

        if generate_llm:
            with st.spinner(t("llm_spinner")):
                llm_payload = generate_market_brief_payload(
                    symbol=selected_symbol,
                    snapshot=snapshot,
                    pair_news=pair_news,
                    general_news=general_news,
                    language_code=language_code,
                )
            if llm_payload.get("status") == "ok":
                st.session_state[llm_key] = llm_payload.get("text")
                st.session_state.pop(llm_notice_key, None)
            else:
                st.session_state[llm_key] = None
                st.session_state[llm_notice_key] = llm_payload.get("message")

        if not GEMINI_API_KEY:
            render_source_note(t("gemini_disabled"))
        elif st.session_state.get(llm_notice_key):
            render_source_note(st.session_state.get(llm_notice_key))
        render_brief_card(st.session_state.get(llm_key), t("llm_placeholder"))

        with st.expander(t("details_expander"), expanded=False):
            detail_left, detail_right = st.columns(2, gap="large")
            with detail_left:
                st.markdown(f'<div class="cm-mini-title">{t("recent_market_data")}</div>', unsafe_allow_html=True)
                market_table = raw_df[["datetime", "open", "high", "low", "close", "volume"]].tail(10).copy()
                st.dataframe(market_table, width="stretch")
            with detail_right:
                st.markdown(f'<div class="cm-mini-title">{t("recent_model_features")}</div>', unsafe_allow_html=True)
                feature_table = live_features_df[["datetime", "price", "volume", "return_24h", "volatility_24h", "rsi_14", "macd"]].tail(10).copy()
                st.dataframe(feature_table, width="stretch")

        with st.expander(t("journal_expander"), expanded=False):
            render_prediction_history_block(selected_symbol)

    elif active_section == "chart":
        st.markdown(f'<div class="cm-section-title">{t("chart_title")}</div>', unsafe_allow_html=True)
        chart_mode, selected_timeframe = render_graph_controls("graph_page")
        period_suffix = t("period_suffix", period=selected_timeframe) if chart_mode == "builtin" else ""
        st.markdown(
            f'<div class="cm-graph-meta" style="margin-top:8px; margin-bottom:10px;">'
            f'<div class="cm-muted-inline">{t("data_meta", pair=PAIR_META[selected_symbol]["label"], period=period_suffix)}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        if chart_mode == "tradingview":
            render_tradingview_widget(selected_symbol, height=620, theme_mode=theme_mode)
        else:
            render_builtin_chart(filter_chart_df(raw_df, selected_timeframe), theme_mode=theme_mode)

    elif active_section == "news":
        st.markdown(f'<div class="cm-section-title">{t("news_background")}</div>', unsafe_allow_html=True)
        left, right = st.columns([1.0, 1.0], gap="large")
        with left:
            st.markdown(f'<div class="cm-mini-title">{t("ticker_news_title")}</div>', unsafe_allow_html=True)
            render_news_panel(pair_news, t("ticker_news_empty"), limit=12)
        with right:
            st.markdown(f'<div class="cm-mini-title">{t("general_market_title")}</div>', unsafe_allow_html=True)
            render_news_panel(general_news, t("market_news_empty"), limit=12)

    elif active_section == "data":
        st.markdown(f'<div class="cm-section-title">{t("data_service_title")}</div>', unsafe_allow_html=True)
        render_status_grid(raw_date, feature_date, change_72h)
        render_prediction_history_block(selected_symbol)
        render_explainability_block(explainability)

        left, right = st.columns(2, gap="large")
        with left:
            st.markdown(f'<div class="cm-mini-title">{t("recent_market_data")}</div>', unsafe_allow_html=True)
            market_table = raw_df[["datetime", "open", "high", "low", "close", "volume"]].tail(20).copy()
            st.dataframe(market_table, width="stretch")
        with right:
            st.markdown(f'<div class="cm-mini-title">{t("recent_model_features")}</div>', unsafe_allow_html=True)
            feature_table = live_features_df[["datetime", "price", "volume", "return_24h", "volatility_24h", "rsi_14", "macd"]].tail(20).copy()
            st.dataframe(feature_table, width="stretch")


if __name__ == "__main__":
    main()
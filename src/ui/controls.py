from html import escape

import streamlit as st

from config import PAIR_META, SYMBOLS
from .i18n import get_current_language, t

def render_asset_toolbar(pair_labels: dict[str, str]) -> tuple[str, bool]:
    lang = get_current_language()
    if "asset_label" not in st.session_state:
        st.session_state["asset_label"] = PAIR_META[SYMBOLS[0]]["label"]
    labels = list(pair_labels.keys())
    if st.session_state["asset_label"] not in labels:
        st.session_state["asset_label"] = labels[0]

    col1, col2, col3 = st.columns([0.90, 0.68, 4.42], gap="small")
    with col1:
        st.markdown(f'<div class="cm-control-label">{escape(t("asset", lang))}</div>', unsafe_allow_html=True)
        selected_label = st.selectbox(t("asset", lang), labels, label_visibility="collapsed", key="asset_label")
        selected_symbol = pair_labels[selected_label]
    with col2:
        st.markdown(
            f'<div class="cm-control-label cm-refresh-market-label">{escape(t("market", lang))}</div>',
            unsafe_allow_html=True,
        )
        force_refresh = st.button(
            t("refresh", lang),
            type="secondary",
            key="refresh_market_button",
            use_container_width=True,
        )
    with col3:
        st.markdown("", unsafe_allow_html=True)
    return selected_symbol, force_refresh

def render_graph_controls(prefix: str) -> tuple[str, str]:
    lang = get_current_language()
    mode_key = f"{prefix}_graph_mode"
    timeframe_key = f"{prefix}_builtin_timeframe"
    mode_aliases = {"TradingView": "tradingview", "Вбудований": "builtin", "Built-in": "builtin"}
    if mode_key not in st.session_state:
        st.session_state[mode_key] = "tradingview"
    if st.session_state[mode_key] in mode_aliases:
        st.session_state[mode_key] = mode_aliases[st.session_state[mode_key]]
    if st.session_state[mode_key] not in ["tradingview", "builtin"]:
        st.session_state[mode_key] = "tradingview"
    if timeframe_key not in st.session_state:
        st.session_state[timeframe_key] = "30D"

    col1, col2, col3 = st.columns([1.15, 3.25, 1.2], gap="medium")
    with col1:
        st.markdown(f'<div class="cm-control-label">{escape(t("graph_mode", lang))}</div>', unsafe_allow_html=True)
        chart_mode = st.selectbox(
            t("graph_mode", lang),
            ["tradingview", "builtin"],
            format_func=lambda key: t("chart_mode_tradingview", lang) if key == "tradingview" else t("chart_mode_builtin", lang),
            label_visibility="collapsed",
            key=mode_key,
        )
    with col2:
        with st.container(key=f"{prefix}_period_controls"):
            if chart_mode == "builtin":
                st.markdown(
                    f'<div class="cm-control-label">{escape(t("chart_period", lang))}</div>',
                    unsafe_allow_html=True,
                )
                selected_timeframe = st.segmented_control(
                    t("chart_period", lang),
                    options=["7D", "30D", "90D", "180D", "1Y", "ALL"],
                    label_visibility="collapsed",
                    key=timeframe_key,
                )
                if selected_timeframe is None:
                    selected_timeframe = st.session_state[timeframe_key]
            else:
                selected_timeframe = st.session_state.get(timeframe_key, "30D")
                st.markdown(
                    f'<div class="cm-control-label">{escape(t("chart_period", lang))}</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="cm-chip">{escape(t("tv_own_intervals", lang))}</div>',
                    unsafe_allow_html=True,
                )
    with col3:
        st.markdown("", unsafe_allow_html=True)
    return chart_mode, selected_timeframe
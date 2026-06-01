from html import escape

import streamlit as st

from config import HORIZON_HOURS, PAIR_META
from .i18n import get_current_language, t

def format_percent(value: float | None) -> str:
    return "—" if value is None else f"{value:.2%}"

def render_hero(selected_symbol: str, raw_date: str) -> None:
    pair_label = PAIR_META[selected_symbol]["label"]
    lang = get_current_language()
    st.markdown(
        f"""
        <div class="cm-title">{escape(t("hero_title", lang))}</div>
        <div class="cm-subline">
            <div class="cm-chip">{escape(t("asset", lang))}: {escape(pair_label)}</div>
            <div class="cm-chip">{escape(t("updated", lang))}: {escape(raw_date)}</div>
            <div class="cm-chip">{escape(t("hero_mode", lang))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="cm-banner">
            {escape(t("hero_banner", lang))}
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_kpi_card(title: str, value: str, subtitle: str, tone: str = "neutral") -> None:
    st.markdown(
        f"""
        <div class="cm-card cm-kpi-card cm-kpi-{tone}">
            <div class="cm-kpi-label">{escape(title)}</div>
            <div class="cm-kpi-value">{escape(value)}</div>
            <div class="cm-kpi-sub">{escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_model_card(state: dict[str, object], prob_up: float, down_threshold: float, up_threshold: float, raw_date: str, feature_date: str, explain_text: str) -> None:
    lang = get_current_language()
    tone_class = {"positive": "cm-model-positive", "negative": "cm-model-negative", "neutral": "cm-model-neutral"}[str(state["tone"])]
    footer = t("model_footer_same", lang) if raw_date == feature_date else t("model_footer_diff", lang)
    st.markdown(
        f"""
        <div class="cm-card {tone_class}">
            <div class="cm-kpi-label">{escape(t("model_assessment", lang))}</div>
            <div class="cm-model-state">{escape(str(state['label']))}</div>
            <div class="cm-model-text">{escape(str(state['summary']))}</div>
            <div class="cm-helper-text">{escape(explain_text)}</div>
            <div class="cm-model-footer">
                <div class="cm-chip">{escape(t("neutral_zone", lang))}: {down_threshold:.0%}–{up_threshold:.0%}</div>
                <div class="cm-chip">{escape(t("probability_up", lang))}: {prob_up:.2%}</div>
                <div class="cm-chip">{escape(t("horizon", lang))}: {HORIZON_HOURS}h</div>
                <div class="cm-chip">{escape(t("model_date", lang))}: {escape(feature_date)}</div>
            </div>
            <div class="cm-footer-note">{escape(footer)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def render_brief_card(llm_text: str | None, placeholder_text: str) -> None:
    if llm_text:
        paragraphs = [p.strip() for p in llm_text.split("\n") if p.strip()]
        content = "".join(f"<p>{escape(p)}</p>" for p in paragraphs)
        body = f'<div class="cm-brief-text">{content}</div>'
    else:
        body = f'<div class="cm-brief-placeholder">{escape(placeholder_text)}</div>'
    st.markdown(f'<div class="cm-llm-shell">{body}</div>', unsafe_allow_html=True)

def render_status_grid(raw_date: str, feature_date: str, change_72h: float | None) -> None:
    lang = get_current_language()
    st.markdown(
        f"""
        <div class="cm-status-grid">
            <div class="cm-status-item"><div class="cm-status-key">{escape(t("last_market_date", lang))}</div><div class="cm-status-value">{escape(raw_date)}</div></div>
            <div class="cm-status-item"><div class="cm-status-key">{escape(t("last_model_date", lang))}</div><div class="cm-status-value">{escape(feature_date)}</div></div>
            <div class="cm-status-item"><div class="cm-status-key">{escape(t("actual_change_72h", lang))}</div><div class="cm-status-value">{escape(format_percent(change_72h))}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
from html import escape

import streamlit as st

from .i18n import LANGUAGE_OPTIONS, SECTION_ALIASES, SECTION_KEYS, get_current_language, t

def render_header() -> tuple[str, str, str]:
    if "nav_section" not in st.session_state:
        st.session_state["nav_section"] = "analytics"
    if st.session_state["nav_section"] in SECTION_ALIASES:
        st.session_state["nav_section"] = SECTION_ALIASES[st.session_state["nav_section"]]
    if st.session_state["nav_section"] not in SECTION_KEYS:
        st.session_state["nav_section"] = "analytics"
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "dark"
    if "language_code" not in st.session_state:
        st.session_state["language_code"] = "uk"
    if st.session_state["language_code"] not in LANGUAGE_OPTIONS:
        st.session_state["language_code"] = "uk"

    language_code = get_current_language()
    col_brand, col_nav, col_chips, col_controls = st.columns([1.05, 1.65, 0.78, 0.30], gap="medium")

    with col_brand:
        st.markdown(
            f"""
            <div class="cm-brand">
                <div class="cm-brand-mark"></div>
                <div>
                    <div class="cm-brand-title">CryptoMind</div>
                    <div class="cm-brand-subtitle">{escape(t("brand_subtitle", language_code))}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_nav:
        active_section = st.segmented_control(
            t("nav_label", language_code),
            options=SECTION_KEYS,
            format_func=lambda key: t(f"nav_{key}", language_code),
            key="nav_section",
            label_visibility="collapsed",
        )
        if active_section is None:
            active_section = st.session_state["nav_section"]

    with col_chips:
        st.markdown(
            f"""
            <div style="display:flex; align-items:center; gap:8px; height:100%; padding-top:10px;">
                <div class="cm-chip"><span class="cm-chip-dot"></span>Binance · 1h</div>
                <div class="cm-chip">{escape(t("chip_horizon", language_code))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_controls:
        col_lang, col_theme = st.columns([1, 1], gap="small")
        with col_lang:
            with st.popover(" ", use_container_width=False):
                st.markdown(f'<div class="cm-mini-title">{escape(t("language_title", language_code))}</div>', unsafe_allow_html=True)
                st.radio(
                    t("language_title", language_code),
                    options=list(LANGUAGE_OPTIONS.keys()),
                    format_func=lambda code: LANGUAGE_OPTIONS[code],
                    key="language_code",
                    label_visibility="collapsed",
                )

        with col_theme:
            is_light = st.session_state.get("theme_mode") == "light"
            icon = "☾" if is_light else "☼"
            if st.button(icon, key="theme_toggle_btn"):
                st.session_state["theme_mode"] = "dark" if is_light else "light"
                st.rerun()

    return active_section, st.session_state["theme_mode"], st.session_state["language_code"]
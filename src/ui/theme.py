import streamlit as st

def inject_ui_theme(theme_mode: str = "dark") -> None:
    is_light = theme_mode == "light"

    if is_light:
        root_vars = """
        --bg-0: #EEF2F8;
        --bg-1: #F7FAFD;
        --line: rgba(45, 86, 148, 0.14);
        --text-main: #0B1B34;
        --text-soft: #436189;
        --text-muted: #6D84A5;
        --accent: #2A7BE4;
        --accent-2: #57B4F2;
        --positive: #1FAA66;
        --negative: #E48A00;
        --neutral: #6A7EF2;
        --surface-a: rgba(255, 255, 255, 0.90);
        --surface-b: rgba(244, 248, 253, 0.94);
        --surface-c: rgba(255, 255, 255, 0.82);
        --shadow-soft: 0 0 0 1px rgba(58, 102, 173, 0.05), 0 10px 26px rgba(65, 93, 136, 0.12);
        """
        app_bg = """
            linear-gradient(180deg, #F4F7FB 0%, #EEF3F9 100%)
        """
        graph_bg = "rgba(235,241,249,0.96)"
        input_bg = "rgba(255,255,255,0.92)"
        button_group_bg = "rgba(232,238,248,0.95)"
        primary_btn = "linear-gradient(135deg, #2A7BE4 0%, #1660C8 100%)"
        secondary_btn = "linear-gradient(135deg, rgba(255, 255, 255, 0.96), rgba(239, 244, 250, 0.98))"
        hover_border = "rgba(87, 180, 242, 0.28)"
        segment_active = "#1A3A6E"
        segment_active_border = "rgba(26, 58, 110, 0.6)"
        segment_active_text = "#FFFFFF"
        segment_inactive_text = "#2D4A73"
        news_bg = "linear-gradient(180deg, rgba(255,255,255,0.94), rgba(244,248,253,0.92))"
        empty_bg = "rgba(255,255,255,0.55)"
        empty_border = "rgba(58, 102, 173, 0.18)"
        control_circle_bg = "#FFFFFF"
        control_circle_bg_hover = "#FFFFFF"
        control_circle_icon = "#111111"
        language_panel_bg = "rgba(255, 255, 255, 0.96)"
        language_panel_inner_bg = "rgba(248, 251, 255, 0.92)"
        language_panel_text = "#0B1B34"
        language_panel_shadow = "0 14px 34px rgba(65, 93, 136, 0.20)"
        plotly_template = "plotly_white"
    else:
        root_vars = """
        --bg-0: #070B14;
        --bg-1: #050914;
        --line: rgba(120, 180, 255, 0.14);
        --text-main: #F4F7FB;
        --text-soft: #B3BED4;
        --text-muted: #7E8CA8;
        --accent: #42C8FF;
        --accent-2: #6BE8FF;
        --positive: #31E6A8;
        --negative: #FFB84D;
        --neutral: #8FA8FF;
        --surface-a: rgba(12, 18, 32, 0.82);
        --surface-b: rgba(9, 14, 26, 0.76);
        --surface-c: rgba(17, 24, 40, 0.88);
        --shadow-soft: 0 0 0 1px rgba(66, 200, 255, 0.05), 0 8px 22px rgba(11, 19, 41, 0.30);
        """
        app_bg = """
            radial-gradient(circle at 0% 0%, rgba(66, 200, 255, 0.08), transparent 22%),
            radial-gradient(circle at 100% 8%, rgba(103, 83, 255, 0.06), transparent 16%),
            radial-gradient(circle at 100% 100%, rgba(48, 230, 168, 0.04), transparent 16%),
            linear-gradient(180deg, #050914 0%, #070B14 100%)
        """
        graph_bg = "rgba(8,13,24,0.88)"
        input_bg = "rgba(15, 23, 42, 0.78)"
        button_group_bg = "rgba(15, 23, 42, 0.76)"
        primary_btn = "linear-gradient(135deg, rgba(34, 71, 126, 0.96), rgba(20, 35, 62, 0.98))"
        secondary_btn = "linear-gradient(135deg, rgba(20, 28, 48, 0.82), rgba(15, 20, 35, 0.92))"
        hover_border = "rgba(107, 232, 255, 0.24)"
        segment_active = "#1E4278"
        segment_active_border = "rgba(66, 200, 255, 0.30)"
        segment_active_text = "#E8F2FF"
        segment_inactive_text = "var(--text-soft)"
        news_bg = "linear-gradient(180deg, rgba(17, 24, 40, 0.88), rgba(12, 18, 32, 0.80))"
        empty_bg = "rgba(255,255,255,0.02)"
        empty_border = "rgba(120, 180, 255, 0.18)"
        control_circle_bg = "rgba(17, 24, 40, 0.92)"
        control_circle_bg_hover = "rgba(24, 33, 54, 0.96)"
        control_circle_icon = "#F4F7FB"
        language_panel_bg = "rgba(8, 13, 24, 0.96)"
        language_panel_inner_bg = "rgba(17, 24, 40, 0.88)"
        language_panel_text = "#F4F7FB"
        language_panel_shadow = "0 18px 42px rgba(0, 0, 0, 0.42)"
        plotly_template = "plotly_dark"

    st.session_state["plotly_template"] = plotly_template
    st.session_state["graph_bg"] = graph_bg
    st.session_state["theme_mode"] = theme_mode

    st.markdown(
        f"""
        <style>
        :root {{
            {root_vars}
        }}

        .stApp {{
            background: {app_bg};
            color: var(--text-main);
        }}

        .block-container {{
            padding-top: 0.65rem !important;
            padding-bottom: 1.6rem !important;
            max-width: 1240px !important;
        }}

        #MainMenu, header, footer {{ visibility: hidden; }}

        .cm-brand {{ display: flex; align-items: center; gap: 12px; padding: 8px 0; }}
        .cm-brand-mark {{
            width: 30px; height: 30px; border-radius: 10px;
            background: radial-gradient(circle at 30% 30%, rgba(107, 232, 255, 0.95), rgba(66, 200, 255, 0.20) 48%, rgba(66, 200, 255, 0.0) 70%);
            box-shadow: 0 0 14px rgba(66, 200, 255, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.08);
            flex-shrink: 0;
        }}
        .cm-brand-title {{ font-size: 1.05rem; font-weight: 800; line-height: 1.1; letter-spacing: -0.02em; }}
        .cm-brand-subtitle {{ font-size: 0.70rem; color: var(--text-muted); margin-top: 3px; }}
        .cm-chip-row {{ display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap; padding-top: 8px; margin-top: 6px; }}
        .cm-chip {{
            display: inline-flex; align-items: center; gap: 7px; padding: 7px 10px; border-radius: 999px;
            background: rgba(255, 255, 255, 0.03); border: 1px solid var(--line); color: var(--text-soft);
            font-size: 0.79rem; line-height: 1; white-space: nowrap; box-shadow: var(--shadow-soft);
        }}
        .cm-chip-dot {{ width: 8px; height: 8px; border-radius: 50%; background: var(--accent-2); box-shadow: 0 0 10px rgba(107, 232, 255, 0.40); }}
        .cm-title {{ font-size: clamp(1.7rem, 2vw, 2.35rem); line-height: 1.04; font-weight: 850; letter-spacing: -0.04em; margin: 0 0 10px 0; }}
        .cm-subline {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 10px; }}
        .cm-banner, .cm-card, .cm-news-shell, .cm-llm-shell, .cm-graph-meta {{
            background: linear-gradient(180deg, var(--surface-a), var(--surface-b));
            border: 1px solid var(--line); box-shadow: var(--shadow-soft); backdrop-filter: blur(14px); border-radius: 18px;
        }}
        .cm-banner {{ padding: 12px 15px; color: var(--text-soft); font-size: 0.92rem; line-height: 1.56; margin-bottom: 12px; }}
        .cm-section-title {{ font-size: 1.08rem; line-height: 1.15; font-weight: 800; letter-spacing: -0.02em; margin: 0 0 12px 0; }}
        .cm-mini-title {{ font-size: 0.98rem; font-weight: 700; color: var(--text-main); margin: 0 0 10px 0; }}
        .cm-card {{ padding: 13px 14px; }}
        .cm-kpi-card {{ min-height: 102px; position: relative; overflow: hidden; margin-bottom: 10px; }}
        .cm-kpi-card::after {{
            content: ""; position: absolute; inset: auto -10% -55% auto; width: 105px; height: 105px;
            background: radial-gradient(circle, rgba(66, 200, 255, 0.12) 0%, rgba(66, 200, 255, 0.0) 70%); pointer-events: none;
        }}
        .cm-kpi-label {{ font-size: 0.75rem; color: var(--text-soft); margin-bottom: 7px; text-transform: uppercase; letter-spacing: 0.08em; }}
        .cm-kpi-value {{ font-size: clamp(1.55rem, 1.7vw, 2.1rem); font-weight: 800; letter-spacing: -0.03em; line-height: 1.02; margin-bottom: 8px; }}
        .cm-kpi-sub {{ font-size: 0.82rem; color: var(--text-muted); line-height: 1.38; }}
        .cm-kpi-positive .cm-kpi-value {{ color: var(--positive); }}
        .cm-kpi-negative .cm-kpi-value {{ color: var(--negative); }}
        .cm-kpi-neutral .cm-kpi-value {{ color: var(--neutral); }}
        .cm-model-state {{ font-size: clamp(1.15rem, 1.35vw, 1.7rem); font-weight: 850; letter-spacing: -0.03em; margin: 5px 0 9px 0; }}
        .cm-model-positive .cm-model-state {{ color: var(--positive); }}
        .cm-model-negative .cm-model-state {{ color: var(--negative); }}
        .cm-model-neutral .cm-model-state {{ color: var(--neutral); }}
        .cm-model-text, .cm-helper-text, .cm-brief-placeholder, .cm-source-note {{ color: var(--text-soft); line-height: 1.56; font-size: 0.91rem; }}
        .cm-model-footer {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 4px; }}
        .cm-footer-note {{ color: var(--text-muted); font-size: 0.80rem; margin-top: 8px; }}
        .cm-status-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-top: 4px; margin-bottom: 10px; }}
        .cm-status-item {{ padding: 12px 13px; border-radius: 16px; background: rgba(255, 255, 255, 0.03); border: 1px solid var(--line); }}
        .cm-status-key {{ color: var(--text-muted); font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 7px; }}
        .cm-status-value {{ color: var(--text-main); font-size: 0.97rem; font-weight: 700; line-height: 1.35; }}
        .cm-muted-inline {{ color: var(--text-muted); font-size: 0.81rem; line-height: 1.45; }}
        .cm-news-shell, .cm-llm-shell, .cm-graph-meta {{ padding: 12px 13px 10px 13px; }}
        .cm-news-scroll {{ max-height: 520px; overflow-y: auto; padding-right: 4px; }}
        .cm-news-scroll::-webkit-scrollbar {{ width: 8px; }}
        .cm-news-scroll::-webkit-scrollbar-thumb {{ background: rgba(120, 180, 255, 0.16); border-radius: 999px; }}
        .cm-news-card {{ padding: 12px 12px 10px 12px; border-radius: 16px; background: {news_bg}; border: 1px solid rgba(120, 180, 255, 0.12); margin-bottom: 9px; }}
        .cm-news-title {{ font-size: 0.95rem; font-weight: 700; line-height: 1.42; margin-bottom: 7px; }}
        .cm-news-title a {{ color: var(--accent); text-decoration: none; }}
        .cm-news-title a:hover {{ text-decoration: underline; }}
        .cm-news-meta {{ font-size: 0.75rem; color: var(--text-muted); margin-bottom: 7px; }}
        .cm-news-desc {{ font-size: 0.88rem; color: var(--text-soft); line-height: 1.48; }}
        .cm-empty-card {{ padding: 13px 13px; border-radius: 15px; background: {empty_bg}; border: 1px dashed {empty_border}; color: var(--text-soft); line-height: 1.52; font-size: 0.90rem; }}
        .cm-brief-text p {{ margin: 0 0 9px 0; color: var(--text-soft); line-height: 1.62; font-size: 0.91rem; }}
        .cm-control-label {{ font-size: 0.73rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-muted); margin-bottom: 5px; }}
        
        /* ── Кнопки ── */
        .stButton button {{
            min-width: 0 !important;
            border-radius: 999px !important;
            font-weight: 700 !important;
            min-height: 42px !important;
            color: var(--text-main) !important;
            font-size: 0.92rem !important;
            white-space: nowrap !important;
            overflow-wrap: normal !important;
            word-break: keep-all !important;
            padding: 0 16px !important;
        }}
        .stButton button[kind="primary"] {{ background: {primary_btn} !important; border: 1px solid rgba(107, 232, 255, 0.20) !important; box-shadow: 0 0 12px rgba(66, 200, 255, 0.10), 0 8px 18px rgba(11, 19, 41, 0.18) !important; color: #FFFFFF !important; }}
        .stButton button[kind="secondary"] {{ width: auto !important; background: {secondary_btn} !important; border: 1px solid rgba(107, 232, 255, 0.10) !important; box-shadow: 0 0 0 1px rgba(66, 200, 255, 0.04), 0 8px 18px rgba(11, 19, 41, 0.10) !important; }}
        .stButton button:hover {{ border-color: {hover_border} !important; color: var(--text-main) !important; }}
        
        /* ── Dropdown: trigger (closed state) ── */
        div[data-baseweb="select"] > div {{
            background: {input_bg} !important;
            border: 1px solid var(--line) !important;
            border-radius: 14px !important;
            color: var(--text-main) !important;
            min-height: 40px !important;
            transition: border-color 0.15s ease !important;
        }}
        div[data-baseweb="select"] > div:hover {{
            border-color: var(--accent) !important;
        }}
        div[data-baseweb="select"] * {{ color: var(--text-main) !important; }}
        div[data-baseweb="select"] svg {{ fill: var(--text-soft) !important; }}

        /* ── Dropdown: open list (portal — mounts at body level) ── */
        [data-baseweb="popover"],
        [data-baseweb="popover"] > div,
        ul[data-baseweb="menu"],
        div[data-baseweb="menu"] {{
            background: {input_bg} !important;
            background-color: {input_bg} !important;
            border: 1px solid var(--line) !important;
            border-radius: 14px !important;
            box-shadow: var(--shadow-soft) !important;
            backdrop-filter: blur(16px) !important;
            overflow: hidden !important;
        }}

        /* ── Option items ── */
        [data-baseweb="menu"] li,
        [data-baseweb="menu"] [role="option"] {{
            background: transparent !important;
            color: var(--text-main) !important;
            font-size: 0.93rem !important;
            padding: 10px 14px !important;
            transition: background 0.12s ease !important;
            border-radius: 0 !important;
        }}
        [data-baseweb="menu"] li:first-child,
        [data-baseweb="menu"] [role="option"]:first-child {{ border-radius: 14px 14px 0 0 !important; }}
        [data-baseweb="menu"] li:last-child,
        [data-baseweb="menu"] [role="option"]:last-child {{ border-radius: 0 0 14px 14px !important; }}

        /* ── Hover / highlighted option ── */
        [data-baseweb="menu"] li:hover,
        [data-baseweb="menu"] [role="option"]:hover,
        [data-baseweb="menu"] [aria-selected="true"],
        [data-baseweb="menu"] [data-highlighted="true"] {{
            background: var(--accent) !important;
            background-color: var(--accent) !important;
            color: #fff !important;
        }}
        [data-baseweb="menu"] li:hover *,
        [data-baseweb="menu"] [role="option"]:hover *,
        [data-baseweb="menu"] [aria-selected="true"] *,
        [data-baseweb="menu"] [data-highlighted="true"] * {{
            color: #fff !important;
        }}

        /* ── Selected value chip inside closed select ── */
        div[data-baseweb="select"] [data-baseweb="tag"] {{
            background: var(--accent) !important;
            border-radius: 8px !important;
        }}
        div[data-baseweb="select"] [data-baseweb="tag"] * {{ color: #fff !important; }}
        
        /* ── Кнопки выбора периодов ── */
        div[data-baseweb="button-group"] {{ background: {button_group_bg}; border: 1px solid var(--line); border-radius: 16px; padding: 6px; gap: 6px; display: flex; flex-wrap: nowrap; align-items: center; overflow-x: auto; overflow-y: hidden; }}
        div[data-baseweb="button-group"] button {{ border-radius: 12px !important; min-height: 34px !important; min-width: 54px !important; font-size: 0.86rem !important; color: {segment_inactive_text} !important; border: 1px solid transparent !important; white-space: nowrap !important; flex: 0 0 auto !important; background: transparent !important; background-color: transparent !important; transition: background 0.18s ease, color 0.18s ease, border-color 0.18s ease !important; }}
        div[data-baseweb="button-group"] button:hover:not([aria-pressed="true"]) {{ background: rgba(66, 120, 200, 0.10) !important; background-color: rgba(66, 120, 200, 0.10) !important; }}
        div[data-baseweb="button-group"] button[aria-pressed="true"] {{ background: {segment_active} !important; background-color: {segment_active} !important; background-image: none !important; color: {segment_active_text} !important; border: 1px solid {segment_active_border} !important; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.18) !important; font-weight: 700 !important; }}
        
        /* ── Круглі кнопки мови та теми ── */
        .st-key-theme_toggle_btn button[kind="secondary"], .st-key-theme_toggle_btn button,
        div[data-testid="stPopover"] button,
        div[data-testid="stPopover"] [data-testid="stBaseButton-secondary"] {{
            background: {control_circle_bg} !important;
            background-color: {control_circle_bg} !important;
            background-image: none !important;
            border: 1px solid var(--line) !important;
            border-radius: 50% !important;
            width: 30px !important;
            height: 30px !important;
            min-width: 30px !important;
            max-width: 30px !important;
            min-height: 30px !important;
            max-height: 30px !important;
            flex-shrink: 0 !important;
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            color: {control_circle_icon} !important;
            padding: 0 !important;
            box-shadow: var(--shadow-soft) !important;
            transition: all 0.2s ease !important;
            margin-top: 8px !important;
            margin-left: auto !important;
            overflow: hidden !important;
        }}
        .st-key-theme_toggle_btn button[kind="secondary"]:hover, .st-key-theme_toggle_btn button:hover,
        div[data-testid="stPopover"] button:hover,
        div[data-testid="stPopover"] [data-testid="stBaseButton-secondary"]:hover {{
            background: {control_circle_bg_hover} !important;
            background-color: {control_circle_bg_hover} !important;
            border-color: var(--accent) !important;
            color: {control_circle_icon} !important;
            transform: scale(1.05);
        }}
        .st-key-theme_toggle_btn button[kind="secondary"], .st-key-theme_toggle_btn button {{
            font-size: 0.9rem !important;
            line-height: 1 !important;
        }}
        .st-key-theme_toggle_btn [data-testid="stBaseButton-secondary"] {{
            margin: 0 !important;
            padding: 0 !important;
        }}
        div[data-testid="stPopover"] {{
            width: 30px !important;
            min-width: 30px !important;
            max-width: 30px !important;
        }}
        div[data-testid="stPopover"] button,
        div[data-testid="stPopover"] [data-testid="stBaseButton-secondary"] {{
            font-size: 0 !important;
            line-height: 0 !important;
        }}
        div[data-testid="stPopover"] button > div,
        div[data-testid="stPopover"] button p,
        div[data-testid="stPopover"] button span,
        div[data-testid="stPopover"] button svg {{
            display: none !important;
            visibility: hidden !important;
            font-size: 0 !important;
            line-height: 0 !important;
            width: 0 !important;
            height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }}
        div[data-testid="stPopover"] button::before,
        div[data-testid="stPopover"] [data-testid="stBaseButton-secondary"]::before {{
            content: "";
            width: 15px;
            height: 15px;
            display: block;
            background-color: {control_circle_icon};
            -webkit-mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='9.2'/%3E%3Cpath d='M3 12h18'/%3E%3Cpath d='M12 2.8c2.4 2.5 3.6 5.6 3.6 9.2S14.4 18.7 12 21.2'/%3E%3Cpath d='M12 2.8C9.6 5.3 8.4 8.4 8.4 12s1.2 6.7 3.6 9.2'/%3E%3C/svg%3E") center / contain no-repeat;
            mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='9.2'/%3E%3Cpath d='M3 12h18'/%3E%3Cpath d='M12 2.8c2.4 2.5 3.6 5.6 3.6 9.2S14.4 18.7 12 21.2'/%3E%3Cpath d='M12 2.8C9.6 5.3 8.4 8.4 8.4 12s1.2 6.7 3.6 9.2'/%3E%3C/svg%3E") center / contain no-repeat;
        }}

        /* ── Додаткові селектори для різних версій Streamlit popover ── */
        .stPopover,
        div[data-testid="stPopover"] {{
            width: 30px !important;
            min-width: 30px !important;
            max-width: 30px !important;
        }}
        .stPopover button,
        .stPopover [role="button"],
        .stPopover [data-testid="stBaseButton-secondary"],
        div[data-testid="stPopover"] button,
        div[data-testid="stPopover"] [role="button"],
        div[data-testid="stPopover"] [data-testid="stBaseButton-secondary"] {{
            width: 30px !important;
            height: 30px !important;
            min-width: 30px !important;
            max-width: 30px !important;
            min-height: 30px !important;
            max-height: 30px !important;
            border-radius: 50% !important;
            background: {control_circle_bg} !important;
            background-color: {control_circle_bg} !important;
            background-image: none !important;
            border: 1px solid var(--line) !important;
            color: {control_circle_icon} !important;
            padding: 0 !important;
            margin-top: 8px !important;
            box-shadow: var(--shadow-soft) !important;
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            overflow: hidden !important;
        }}
        .stPopover button *,
        .stPopover [role="button"] *,
        div[data-testid="stPopover"] button *,
        div[data-testid="stPopover"] [role="button"] * {{
            display: none !important;
            visibility: hidden !important;
            width: 0 !important;
            height: 0 !important;
            font-size: 0 !important;
            line-height: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
        }}
        .stPopover button::before,
        .stPopover [role="button"]::before,
        .stPopover [data-testid="stBaseButton-secondary"]::before,
        div[data-testid="stPopover"] button::before,
        div[data-testid="stPopover"] [role="button"]::before,
        div[data-testid="stPopover"] [data-testid="stBaseButton-secondary"]::before {{
            content: "" !important;
            display: block !important;
            visibility: visible !important;
            width: 15px !important;
            height: 15px !important;
            min-width: 15px !important;
            min-height: 15px !important;
            background-color: {control_circle_icon} !important;
            -webkit-mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='9.2'/%3E%3Cpath d='M3 12h18'/%3E%3Cpath d='M12 2.8c2.4 2.5 3.6 5.6 3.6 9.2S14.4 18.7 12 21.2'/%3E%3Cpath d='M12 2.8C9.6 5.3 8.4 8.4 8.4 12s1.2 6.7 3.6 9.2'/%3E%3C/svg%3E") center / contain no-repeat !important;
            mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.9' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='9.2'/%3E%3Cpath d='M3 12h18'/%3E%3Cpath d='M12 2.8c2.4 2.5 3.6 5.6 3.6 9.2S14.4 18.7 12 21.2'/%3E%3Cpath d='M12 2.8C9.6 5.3 8.4 8.4 8.4 12s1.2 6.7 3.6 9.2'/%3E%3C/svg%3E") center / contain no-repeat !important;
        }}
        .stPopover button:hover,
        .stPopover [role="button"]:hover,
        div[data-testid="stPopover"] button:hover,
        div[data-testid="stPopover"] [role="button"]:hover {{
            background: {control_circle_bg_hover} !important;
            background-color: {control_circle_bg_hover} !important;
            border-color: var(--accent) !important;
            color: {control_circle_icon} !important;
            transform: scale(1.05);
        }}
        div[role="dialog"] div[data-baseweb="radio"] label {{
            color: var(--text-main) !important;
        }}

        /* ── Блок вибору мови (адаптується під тему) ── */
        div[data-testid="stPopoverBody"] {{
            background: {language_panel_bg} !important;
            background-color: {language_panel_bg} !important;
            border: 1px solid var(--line) !important;
            border-radius: 18px !important;
            box-shadow: {language_panel_shadow} !important;
            padding: 16px !important;
            min-width: 170px !important;
            max-width: 180px !important;
            margin-left: 40px !important; 
        }}
        div[data-testid="stPopoverBody"] > div,
        div[data-testid="stPopoverBody"] section,
        div[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"],
        div[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"] > div,
        div[data-testid="stPopoverBody"] div[data-baseweb="radio"],
        div[data-testid="stPopoverBody"] div[data-baseweb="radio"] > div,
        div[data-testid="stPopoverBody"] .stRadio {{
            background: transparent !important;
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
            border-radius: 0 !important;
        }}
        div[data-testid="stPopoverBody"] *,
        div[role="dialog"] div[data-testid="stPopoverBody"] * {{
            color: {language_panel_text} !important;
        }}
        div[data-testid="stPopoverBody"] .cm-mini-title {{
            margin-bottom: 12px !important;
            color: {language_panel_text} !important;
        }}
        div[data-testid="stPopoverBody"] label,
        div[data-testid="stPopoverBody"] [data-baseweb="radio"] label {{
            color: {language_panel_text} !important;
        }}

        /* ── ГЛОБАЛЬНЫЙ СБРОС ДЛЯ ВСЕХ EXPANDER ── */
        details {{
            margin-top: 8px !important;
            border-radius: 18px !important;
            border: 1px solid var(--line) !important;
            background: linear-gradient(180deg, var(--surface-a), var(--surface-b)) !important;
            box-shadow: var(--shadow-soft) !important;
            overflow: hidden !important;
        }}
        summary, 
        summary:hover, 
        summary:focus, 
        summary:active, 
        details[open] summary {{
            background: transparent !important;
            background-color: transparent !important;
            outline: none !important;
            list-style: none !important;
        }}
        summary, summary p, summary span, summary svg {{
            color: var(--text-main) !important;
            fill: var(--text-main) !important;
            font-weight: 600 !important;
        }}
        summary:hover {{
            background-color: rgba(120, 180, 255, 0.08) !important;
        }}
        summary:hover p, summary:hover span, summary:hover svg {{
            color: var(--accent) !important;
            fill: var(--accent) !important;
        }}

        .stDataFrame, div[data-testid="stDataFrame"] {{ 
            margin-top: 10px !important; 
            border-radius: 16px !important; 
            overflow: hidden !important; 
            border: 1px solid rgba(120, 180, 255, 0.12) !important; 
        }}

        @media (max-width: 1100px) {{ 
            .cm-status-grid {{ grid-template-columns: 1fr; }} 
            .cm-kpi-card {{ min-height: 96px; }} 
        }}


        /* =========================================
           МОБИЛЬНАЯ АДАПТАЦИЯ (MAX-WIDTH: 768px)
           ========================================= */

        @media (max-width: 768px) {{
            .block-container {{
                position: relative !important;
                padding-left: 1rem !important;
                padding-right: 1rem !important;
                padding-top: 1.5rem !important;
                max-width: 100% !important;
                overflow-x: hidden !important;
            }}

            /* --- 1. ШАПКА: Иконки абсолютно в правый верхний угол --- */
            .st-key-theme_toggle_btn {{
                position: absolute !important;
                top: 1.5rem !important;
                right: 1rem !important;
                z-index: 1000 !important;
                width: 30px !important;
                margin: 0 !important;
            }}
            div[data-testid="stHorizontalBlock"]:first-of-type div[data-testid="stPopover"] {{
                position: absolute !important;
                top: 1.5rem !important;
                right: calc(1rem + 38px) !important;
                z-index: 1000 !important;
                width: 30px !important;
                margin: 0 !important;
            }}
            div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="column"]:nth-child(4) {{
                display: none !important;
            }}
            div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="column"]:nth-child(1) {{
                max-width: calc(100% - 90px) !important;
            }}

            /* --- 2. ПАНЕЛЬ 1: Актив + Ринок / Оновити --- */
            div[data-testid="stHorizontalBlock"]:has(.st-key-refresh_market_button) {{
                display: grid !important;
                grid-template-columns: minmax(0, calc(100% - 150px)) 140px !important;
                gap: 8px !important;
                align-items: end !important;
                width: 100% !important;
                max-width: 100% !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.st-key-refresh_market_button) > div[data-testid="column"] {{
                width: 100% !important;
                min-width: 0 !important;
                max-width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.st-key-refresh_market_button) > div[data-testid="column"]:nth-child(3) {{
                display: none !important;
            }}
            .cm-refresh-market-label {{
                width: 140px !important;
                max-width: 140px !important;
                text-align: left !important;
            }}
            .st-key-refresh_market_button,
            .st-key-refresh_market_button div[data-testid="stButton"],
            .st-key-refresh_market_button button {{
                width: 140px !important;
                min-width: 140px !important;
                max-width: 140px !important;
            }}
            .st-key-refresh_market_button button {{
                padding-left: 8px !important;
                padding-right: 8px !important;
            }}
            .st-key-asset_label,
            .st-key-asset_label div[data-testid="stSelectbox"],
            .st-key-asset_label div[data-baseweb="select"] {{
                width: 100% !important;
                max-width: 100% !important;
                min-width: 0 !important;
            }}

            /* --- 3. ПАНЕЛЬ 2: Режим графіка + Період графіка (на всех вкладках) --- */
            div[data-testid="stHorizontalBlock"]:has(.st-key-analytics_graph_mode),
            div[data-testid="stHorizontalBlock"]:has(.st-key-graph_page_graph_mode) {{
                display: grid !important;
                grid-template-columns: minmax(0, calc(100% - 158px)) 150px !important;
                gap: 8px !important;
                align-items: end !important;
                width: 100% !important;
                max-width: 100% !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.st-key-analytics_graph_mode) > div[data-testid="column"],
            div[data-testid="stHorizontalBlock"]:has(.st-key-graph_page_graph_mode) > div[data-testid="column"] {{
                width: 100% !important;
                min-width: 0 !important;
                max-width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.st-key-analytics_graph_mode) > div[data-testid="column"]:nth-child(3),
            div[data-testid="stHorizontalBlock"]:has(.st-key-graph_page_graph_mode) > div[data-testid="column"]:nth-child(3) {{
                display: none !important;
            }}
            .st-key-analytics_graph_mode,
            .st-key-graph_page_graph_mode,
            .st-key-analytics_graph_mode div[data-testid="stSelectbox"],
            .st-key-graph_page_graph_mode div[data-testid="stSelectbox"],
            .st-key-analytics_graph_mode div[data-baseweb="select"],
            .st-key-graph_page_graph_mode div[data-baseweb="select"] {{
                width: 100% !important;
                max-width: 100% !important;
                min-width: 0 !important;
            }}
            .st-key-analytics_period_controls,
            .st-key-graph_page_period_controls {{
                width: 150px !important;
                max-width: 150px !important;
                min-width: 0 !important;
                position: relative !important;
                z-index: 5 !important;
                transform: translateY(-18px) !important;
            }}

            .st-key-analytics_period_controls .cm-control-label,
            .st-key-graph_page_period_controls .cm-control-label {{
                width: 150px !important;
                max-width: 150px !important;
                white-space: nowrap !important;
                text-align: left !important;
                margin-bottom: 5px !important;
            }}

            .st-key-analytics_period_controls .cm-chip,
            .st-key-graph_page_period_controls .cm-chip {{
                width: 95px !important;
                max-width: 135px !important;
                height: 20px !important;
                min-height: 20px !important;
                max-height: 20px !important;
                padding: 0 10px !important;
                box-sizing: border-box !important;
                display: inline-flex !important;
                align-items: center !important;
                justify-content: center !important;
                overflow: hidden !important;
                white-space: nowrap !important;
                font-size: 0 !important;
                line-height: 1 !important;
                margin: 0 !important;
            }}

            .st-key-analytics_period_controls .cm-chip::before,
            .st-key-graph_page_period_controls .cm-chip::before {{
                content: "TradingView";
                font-size: 0.82rem !important;
                line-height: 1 !important;
                color: inherit !important;
                white-space: nowrap !important;
            }}

            .st-key-analytics_period_controls div[data-baseweb="button-group"],
            .st-key-graph_page_period_controls div[data-baseweb="button-group"] {{
                width: 150px !important;
                max-width: 150px !important;
                overflow-x: auto !important;
            }}

            /* --- 4. ПЛИТКА 2x2 ДЛЯ KPI --- */
            div[data-testid="stHorizontalBlock"]:has(.cm-kpi-card) {{
                display: grid !important;
                grid-template-columns: 1fr 1fr !important;
                gap: 10px !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.cm-kpi-card) > div[data-testid="column"] {{
                width: 100% !important;
                min-width: 0 !important;
                max-width: 100% !important;
                margin: 0 !important;
                padding: 0 !important; 
            }}
            .cm-kpi-card {{
                min-height: 80px !important;
                padding: 10px !important;
            }}
            .cm-kpi-value {{
                font-size: 1.15rem !important;
                word-break: break-word !important;
            }}
            .cm-kpi-label {{
                font-size: 0.65rem !important;
            }}
            .cm-kpi-sub {{
                font-size: 0.70rem !important;
            }}

            /* --- 5. ГРАФИК + НОВОСТИ: под графиком и по ширине как нижние карточки --- */

            .st-key-analytics_chart_news_layout,
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) {{
                width: calc(100% + 12px) !important;
                max-width: calc(100% + 12px) !important;
                margin-left: 0 !important;
                margin-right: 0 !important;
                padding-left: 0 !important;
                padding-right: 0 !important;
                transform: none !important;
                box-sizing: border-box !important;
                overflow: visible !important;
            }}

            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) {{
                display: grid !important;
                grid-template-columns: 1fr !important;
                gap: 16px !important;
            }}

            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) > div[data-testid="column"] {{
                width: 100% !important;
                min-width: 100% !important;
                max-width: 100% !important;
                flex: 0 0 100% !important;
                flex-basis: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
                box-sizing: border-box !important;
            }}

            /* Streamlit иногда добавляет внутренние обёртки внутри колонок — убираем их боковые отступы */
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) > div[data-testid="column"] > div,
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) [data-testid="stVerticalBlock"],
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) [data-testid="stElementContainer"],
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) [data-testid="stMarkdownContainer"] {{
                width: 100% !important;
                max-width: 100% !important;
                margin-left: 0 !important;
                margin-right: 0 !important;
                padding-left: 0 !important;
                padding-right: 0 !important;
                box-sizing: border-box !important;
            }}

            /* Порядок: график сверху, новости снизу */
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) > div[data-testid="column"]:nth-child(1) {{
                order: 1 !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) > div[data-testid="column"]:nth-child(2) {{
                order: 2 !important;
            }}

            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) iframe,
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) iframe[title="streamlit.components.v1.html"],
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) .cm-graph-meta,
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) .cm-news-shell,
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) .cm-news-scroll,
            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) .cm-news-card {{
                display: block !important;
                width: 100% !important;
                min-width: 100% !important;
                max-width: 100% !important;
                margin-left: 0 !important;
                margin-right: 0 !important;
                box-sizing: border-box !important;
            }}

            div[data-testid="stHorizontalBlock"]:has(.cm-news-shell) .cm-news-scroll {{
                max-height: 420px !important;
            }}

            /* Страховка от оставшегося сдвига Streamlit-колонки на телефоне */
            .st-key-analytics_chart_news_layout div[data-testid="column"] {{
                padding-left: 0 !important;
                padding-right: 0 !important;
            }}

            /* --- 6. КНОПКА "Оновити аналітику" --- */
            div[data-testid="stHorizontalBlock"]:has(.st-key-llm_button_analytics) {{
                display: flex !important;
                flex-direction: column !important;
                align-items: stretch !important;
                gap: 6px !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.st-key-llm_button_analytics) > div[data-testid="column"] {{
                width: 100% !important;
                max-width: 100% !important;
                padding: 0 !important; 
            }}
            div[data-testid="stHorizontalBlock"]:has(.st-key-llm_button_analytics) .cm-control-label {{
                margin-top: 0 !important;
                margin-bottom: 5px !important;
                text-align: left !important;
            }}
            .st-key-llm_button_analytics,
            .st-key-llm_button_analytics div[data-testid="stButton"],
            .st-key-llm_button_analytics button {{
                width: 100% !important;
                max-width: 100% !important;
            }}
            .st-key-llm_button_analytics button {{
                min-height: 46px !important;
                justify-content: center !important;
            }}

            /* --- 7. ОБЩАЯ КОМПАКТНОСТЬ --- */
            .cm-title {{
                font-size: 1.4rem !important;
                line-height: 1.2 !important;
            }}
            .cm-brand-title {{
                font-size: 0.95rem !important;
            }}
        }}

        @media (max-width: 480px) {{
            .cm-kpi-value {{
                font-size: 1rem !important;
            }}
            .cm-status-item {{
                padding: 8px 10px !important;
            }}
            .cm-status-value {{
                font-size: 0.85rem !important;
            }}
            div[data-baseweb="button-group"] {{
                overflow-x: auto !important;
            }}
        }}
        @media (max-width: 768px) {{
            /* Коли увімкнений вбудований графік, період не стискаємо у правій маленькій колонці */
            div[data-testid="stHorizontalBlock"]:has(.st-key-analytics_period_controls div[data-baseweb="button-group"]),
            div[data-testid="stHorizontalBlock"]:has(.st-key-graph_page_period_controls div[data-baseweb="button-group"]) {{
                display: grid !important;
                grid-template-columns: 1fr !important;
                gap: 10px !important;
                align-items: stretch !important;
                width: 100% !important;
                max-width: 100% !important;
            }}

            div[data-testid="stHorizontalBlock"]:has(.st-key-analytics_period_controls div[data-baseweb="button-group"]) > div[data-testid="column"],
            div[data-testid="stHorizontalBlock"]:has(.st-key-graph_page_period_controls div[data-baseweb="button-group"]) > div[data-testid="column"] {{
                width: 100% !important;
                min-width: 0 !important;
                max-width: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
            }}

            div[data-testid="stHorizontalBlock"]:has(.st-key-analytics_period_controls div[data-baseweb="button-group"]) > div[data-testid="column"]:nth-child(3),
            div[data-testid="stHorizontalBlock"]:has(.st-key-graph_page_period_controls div[data-baseweb="button-group"]) > div[data-testid="column"]:nth-child(3) {{
                display: none !important;
            }}

            .st-key-analytics_period_controls:has(div[data-baseweb="button-group"]),
            .st-key-graph_page_period_controls:has(div[data-baseweb="button-group"]) {{
                width: 100% !important;
                max-width: 100% !important;
                min-width: 0 !important;
                transform: none !important;
                margin-top: 2px !important;
            }}

            .st-key-analytics_period_controls:has(div[data-baseweb="button-group"]) .cm-control-label,
            .st-key-graph_page_period_controls:has(div[data-baseweb="button-group"]) .cm-control-label {{
                width: 100% !important;
                max-width: 100% !important;
                margin-bottom: 5px !important;
            }}

            .st-key-analytics_period_controls div[data-baseweb="button-group"],
            .st-key-graph_page_period_controls div[data-baseweb="button-group"] {{
                width: 100% !important;
                max-width: 100% !important;
                overflow-x: auto !important;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
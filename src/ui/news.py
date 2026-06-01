from html import escape
from textwrap import dedent

import streamlit as st

def build_news_cards_html(news_items: list[dict], empty_text: str, limit: int = 10) -> str:
    if not news_items:
        return f'<div class="cm-empty-card">{escape(empty_text)}</div>'
    cards: list[str] = []
    for item in news_items[:limit]:
        title = escape(item.get("title", "Без заголовка"))
        source = escape(item.get("source", "Unknown"))
        published_at = escape(item.get("published_at", ""))
        description = escape(item.get("description", "")[:220])
        url = item.get("url", "").strip()
        title_html = f'<a href="{escape(url, quote=True)}" target="_blank">{title}</a>' if url else title
        meta = " | ".join([part for part in [source, published_at] if part])
        cards.append(
            dedent(
                f"""
                <div class="cm-news-card">
                    <div class="cm-news-title">{title_html}</div>
                    <div class="cm-news-meta">{escape(meta)}</div>
                    <div class="cm-news-desc">{description}</div>
                </div>
                """
            ).strip()
        )
    return "".join(cards)

def render_news_panel(news_items: list[dict], empty_text: str, limit: int = 10) -> None:
    cards_html = build_news_cards_html(news_items, empty_text, limit)
    panel_html = dedent(f'<div class="cm-news-shell"><div class="cm-news-scroll">{cards_html}</div></div>').strip()
    st.markdown(panel_html, unsafe_allow_html=True)

def render_source_note(message: str) -> None:
    if not message:
        return
    st.markdown(f'<div class="cm-card" style="padding:10px 12px; margin-bottom:10px;"><div class="cm-source-note">{escape(message)}</div></div>', unsafe_allow_html=True)
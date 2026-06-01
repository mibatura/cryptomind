import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from .i18n import t

TIMEFRAME_OPTIONS = {
    "7D": 7,
    "30D": 30,
    "90D": 90,
    "180D": 180,
    "1Y": 365,
    "ALL": None,
}

TRADINGVIEW_SYMBOL_MAP = {
    "BTCUSDT": "BINANCE:BTCUSDT",
    "ETHUSDT": "BINANCE:ETHUSDT",
    "SOLUSDT": "BINANCE:SOLUSDT",
    "TONUSDT": "BINANCE:TONUSDT",
    "XRPUSDT": "BINANCE:XRPUSDT",
}

def filter_chart_df(raw_df: pd.DataFrame, timeframe_label: str | None) -> pd.DataFrame:
    timeframe_label = timeframe_label or "30D"
    days = TIMEFRAME_OPTIONS.get(timeframe_label)
    if days is None:
        return raw_df.copy()
    latest_dt = raw_df["datetime"].max()
    cutoff = latest_dt - pd.Timedelta(days=days)
    return raw_df[raw_df["datetime"] >= cutoff].copy()

def render_tradingview_widget(symbol: str, interval: str = "60", height: int = 510, theme_mode: str = "dark") -> None:
    tv_symbol = TRADINGVIEW_SYMBOL_MAP[symbol]
    container_id = f"tradingview_{symbol.lower()}"
    tv_theme = "light" if theme_mode == "light" else "dark"
    toolbar_bg = "#F4F7FB" if theme_mode == "light" else "#0B1220"
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        html, body {{ margin: 0; padding: 0; background: transparent; overflow: hidden; }}
        .tv-wrap {{ width: 100%; height: {height}px; border-radius: 16px; overflow: hidden; }}
        #{container_id} {{ width: 100%; height: {height}px; }}
      </style>
    </head>
    <body>
      <div class="tv-wrap"><div id="{container_id}"></div></div>
      <script type="text/javascript" src="https://s3.tradingview.com/tv.js"></script>
      <script type="text/javascript">
        new TradingView.widget({{
          "container_id": "{container_id}",
          "width": "100%",
          "height": {height},
          "symbol": "{tv_symbol}",
          "interval": "{interval}",
          "timezone": "Etc/UTC",
          "theme": "{tv_theme}",
          "style": "1",
          "locale": "en",
          "toolbar_bg": "{toolbar_bg}",
          "enable_publishing": false,
          "allow_symbol_change": false,
          "hide_top_toolbar": false,
          "hide_side_toolbar": false,
          "withdateranges": true,
          "calendar": false,
          "support_host": "https://www.tradingview.com"
        }});
      </script>
    </body>
    </html>
    """
    components.html(html, height=height + 8)

def render_builtin_chart(raw_df: pd.DataFrame, theme_mode: str = "dark") -> None:
    template = st.session_state.get("plotly_template", "plotly_dark")
    graph_bg = st.session_state.get("graph_bg", "rgba(8,13,24,0.88)")
    font_color = "#0B1B34" if theme_mode == "light" else "#F4F7FB"
    grid = "rgba(90,120,170,0.12)" if theme_mode == "light" else "rgba(120,180,255,0.10)"

    fig = go.Figure(data=[go.Candlestick(x=raw_df["datetime"], open=raw_df["open"], high=raw_df["high"], low=raw_df["low"], close=raw_df["close"], name=t("price_axis"))])
    fig.update_layout(
        height=470,
        margin=dict(l=8, r=8, t=18, b=8),
        xaxis_title=None,
        yaxis_title=t("price_axis"),
        xaxis_rangeslider_visible=False,
        template=template,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=graph_bg,
        font=dict(color=font_color),
    )
    fig.update_xaxes(gridcolor=grid)
    fig.update_yaxes(gridcolor=grid)
    st.plotly_chart(fig, use_container_width=True)
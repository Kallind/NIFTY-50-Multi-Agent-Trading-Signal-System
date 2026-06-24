"""
Chart generator: dark-theme candlestick chart with RSI and MACD subplots.
Saves PNG to charts/ directory; returns the file path.
"""

import warnings
import logging
warnings.filterwarnings("ignore")
logging.getLogger("matplotlib").setLevel(logging.ERROR)

# ── Compatibility patch: pydantic v2 + mplfinance version conflict ──────────
import builtins
_orig_warn = warnings.warn
def _safe_warn(msg, *args, **kwargs):
    kwargs.pop("skip_file_prefixes", None)
    _orig_warn(msg, *args, **kwargs)
warnings.warn = _safe_warn
# ───────────────────────────────────────────────────────────────────────────

import yfinance as yf
import pandas as pd
import pandas_ta as ta
import mplfinance as mpf
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path
from datetime import datetime

CHARTS_DIR = Path("charts")
CHARTS_DIR.mkdir(exist_ok=True)

# Use built-in style name to avoid pydantic/mpf version conflicts
_STYLE = "nightclouds"


def _signal_color(signal: str) -> str:
    s = signal.upper()
    if "STRONG BUY"  in s: return "#00e676"
    if "BUY"         in s: return "#69f0ae"
    if "STRONG SELL" in s: return "#ff1744"
    if "SELL"        in s: return "#ff5252"
    return "#ffab00"


def generate_chart(
    ticker:       str,
    company_name: str  = "",
    signal:       str  = "NEUTRAL",
    confidence:   int  = 50,
    tech_score:   int  = 50,
    fund_score:   int  = 50,
    news_score:   int  = 50,
    sent_score:   int  = 0,
) -> str:
    """
    Generate a professional candlestick chart with indicators.
    Returns the absolute path to the saved PNG, or empty string on failure.
    """
    try:
        df = yf.Ticker(ticker).history(period="4mo", interval="1d")
        if df.empty or len(df) < 30:
            return ""

        # ── Indicators ────────────────────────────────────────────────────────
        df["EMA20"] = ta.ema(df["Close"], length=20)
        ema50 = ta.ema(df["Close"], length=50)
        df["EMA50"] = ema50 if ema50 is not None else df["Close"].rolling(50).mean()

        bb = ta.bbands(df["Close"], length=20)
        # Column names vary between pandas-ta versions
        bbu_col = next((c for c in bb.columns if c.startswith("BBU")), bb.columns[2])
        bbl_col = next((c for c in bb.columns if c.startswith("BBL")), bb.columns[0])
        df["BB_U"] = bb[bbu_col]
        df["BB_L"] = bb[bbl_col]

        df["RSI"]  = ta.rsi(df["Close"], length=14)

        macd = ta.macd(df["Close"])
        df["MACD"]     = macd["MACD_12_26_9"]
        df["MACD_sig"] = macd["MACDs_12_26_9"]
        df["MACD_his"] = macd["MACDh_12_26_9"]

        # Drop only rows where core OHLCV is missing; ffill indicator NaNs
        df[["EMA20","EMA50","BB_U","BB_L","RSI","MACD","MACD_sig","MACD_his"]] = \
            df[["EMA20","EMA50","BB_U","BB_L","RSI","MACD","MACD_sig","MACD_his"]].ffill()
        df.dropna(subset=["Close","MACD","RSI","BB_U"], inplace=True)
        if len(df) < 5:
            return ""

        # ── mplfinance additional plots ───────────────────────────────────────
        hist_colors = ["#00e676" if v >= 0 else "#ff1744" for v in df["MACD_his"]]
        apds = [
            mpf.make_addplot(df["EMA20"], color="#00b0ff", width=1.3),
            mpf.make_addplot(df["BB_U"],  color="#607d8b", width=0.8, linestyle="--"),
            mpf.make_addplot(df["BB_L"],  color="#607d8b", width=0.8, linestyle="--"),
            # RSI panel
            mpf.make_addplot(df["RSI"],   panel=1, color="#ce93d8", width=1.3, ylabel="RSI(14)"),
            mpf.make_addplot(pd.Series([70]*len(df), index=df.index), panel=1, color="#ff1744", width=0.7, linestyle="--"),
            mpf.make_addplot(pd.Series([30]*len(df), index=df.index), panel=1, color="#00e676", width=0.7, linestyle="--"),
            # MACD panel
            mpf.make_addplot(df["MACD"],     panel=2, color="#40c4ff", width=1.3, ylabel="MACD"),
            mpf.make_addplot(df["MACD_sig"], panel=2, color="#ff6d00", width=1.3),
            mpf.make_addplot(df["MACD_his"], panel=2, type="bar", color=hist_colors, alpha=0.7),
        ]

        sig_color = _signal_color(signal)
        display   = (company_name or ticker.replace(".NS", "")).upper()
        date_str  = datetime.now().strftime("%d %b %Y")

        fig, axes = mpf.plot(
            df,
            type="candle",
            style=_STYLE,
            addplot=apds,
            volume=True,
            panel_ratios=(4, 1.2, 1.2),
            figsize=(15, 10),
            returnfig=True,
            tight_layout=True,
        )

        # ── Custom title block ────────────────────────────────────────────────
        fig.suptitle(
            f"{display}  |  {signal}  ({confidence}% confidence)  |  {date_str}",
            color=sig_color,
            fontsize=15,
            fontweight="bold",
            y=0.995,
            fontfamily="monospace",
        )

        # ── Score bar at bottom ───────────────────────────────────────────────
        score_txt = (
            f"📈 Tech {tech_score}/100   "
            f"💰 Fund {fund_score}/100   "
            f"📰 News {news_score}/100   "
            f"😊 Sent {sent_score:+d}"
        )
        fig.text(0.5, 0.002, score_txt, ha="center", va="bottom",
                 color="#aaaaaa", fontsize=10, fontfamily="monospace")

        # ── Save ──────────────────────────────────────────────────────────────
        out = CHARTS_DIR / f"{ticker.replace('.NS','').replace('&','')}_{datetime.now().strftime('%Y%m%d')}.png"
        fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="#0d1117")
        plt.close(fig)
        return str(out)

    except Exception as e:
        print(f"[chart_generator] Error for {ticker}: {e}")
        return ""

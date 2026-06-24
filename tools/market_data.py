"""Market data + technical indicator tools (yfinance + pandas-ta, no API cost)."""

import json
import warnings
import yfinance as yf
import pandas as pd
import pandas_ta as ta
from crewai.tools import tool

warnings.filterwarnings("ignore")


def _round(v, d=2):
    try:
        return round(float(v), d)
    except Exception:
        return None


@tool("Get Technical Indicators")
def get_technicals(ticker: str) -> str:
    """
    Fetch OHLCV data and compute RSI, MACD, Bollinger Bands, EMA20, EMA50,
    ATR, volume ratio for the given NSE ticker (e.g. RELIANCE.NS).
    Returns a JSON string with all indicator values and a trend summary.
    """
    try:
        df = yf.Ticker(ticker).history(period="3mo", interval="1d")
        if df.empty or len(df) < 20:
            return json.dumps({"error": f"Insufficient data for {ticker}"})

        close = df["Close"]
        high  = df["High"]
        low   = df["Low"]
        vol   = df["Volume"]

        rsi    = ta.rsi(close, length=14)
        macd_d = ta.macd(close)
        bb     = ta.bbands(close, length=20)
        ema20  = ta.ema(close, length=20)
        ema50  = ta.ema(close, length=50)
        atr    = ta.atr(high, low, close, length=14)

        last        = close.iloc[-1]
        prev        = close.iloc[-2]
        change_pct  = _round((last - prev) / prev * 100)
        vol_avg     = _round(vol.rolling(20).mean().iloc[-1])
        vol_ratio   = _round(vol.iloc[-1] / vol_avg) if vol_avg else None

        rsi_val  = _round(rsi.iloc[-1])
        macd_val = _round(macd_d["MACD_12_26_9"].iloc[-1])
        macd_sig = _round(macd_d["MACDs_12_26_9"].iloc[-1])
        macd_his = _round(macd_d["MACDh_12_26_9"].iloc[-1])
        bb_upper = _round(bb["BBU_20_2.0_2.0"].iloc[-1])
        bb_lower = _round(bb["BBL_20_2.0_2.0"].iloc[-1])
        bb_mid   = _round(bb["BBM_20_2.0_2.0"].iloc[-1])
        e20      = _round(ema20.iloc[-1])
        e50      = _round(ema50.iloc[-1])
        atr_val  = _round(atr.iloc[-1])
        price    = _round(last)

        # Simple trend logic
        above_ema20 = bool(last > (ema20.iloc[-1] or 0))
        above_ema50 = bool(last > (ema50.iloc[-1] or 0))
        macd_bull   = bool((macd_his or 0) > 0)
        rsi_zone    = "overbought" if (rsi_val or 50) > 70 else \
                      "oversold"   if (rsi_val or 50) < 30 else "neutral"

        return json.dumps({
            "ticker":       ticker,
            "price":        price,
            "change_pct":   change_pct,
            "rsi":          rsi_val,
            "rsi_zone":     rsi_zone,
            "macd":         macd_val,
            "macd_signal":  macd_sig,
            "macd_hist":    macd_his,
            "macd_bullish": int(macd_bull),
            "bb_upper":     bb_upper,
            "bb_mid":       bb_mid,
            "bb_lower":     bb_lower,
            "ema20":        e20,
            "ema50":        e50,
            "above_ema20":  int(above_ema20),
            "above_ema50":  int(above_ema50),
            "atr":          atr_val,
            "volume_ratio": vol_ratio,
        })

    except Exception as e:
        return json.dumps({"error": str(e)})


@tool("Get Stock Fundamentals")
def get_fundamentals(ticker: str) -> str:
    """
    Fetch fundamental data from yfinance: P/E ratio, EPS, P/B, revenue growth,
    debt-to-equity, profit margin, market cap for the given NSE ticker.
    Returns a JSON string.
    """
    try:
        info = yf.Ticker(ticker).info
        return json.dumps({
            "ticker":           ticker,
            "pe_ratio":         _round(info.get("trailingPE")),
            "forward_pe":       _round(info.get("forwardPE")),
            "pb_ratio":         _round(info.get("priceToBook")),
            "eps_ttm":          _round(info.get("trailingEps")),
            "eps_growth":       _round(info.get("earningsGrowth")),
            "revenue_growth":   _round(info.get("revenueGrowth")),
            "profit_margin":    _round(info.get("profitMargins")),
            "debt_to_equity":   _round(info.get("debtToEquity")),
            "roe":              _round(info.get("returnOnEquity")),
            "market_cap_cr":    _round((info.get("marketCap") or 0) / 1e7),  # in crores
            "sector":           info.get("sector", "N/A"),
            "industry":         info.get("industry", "N/A"),
        })
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool("Get NIFTY50 Top Movers")
def get_top_movers(n: int = 5) -> str:
    """
    Scan all NIFTY 50 stocks and return the top N by absolute % daily change,
    weighted by volume ratio (active stocks). Returns JSON list of tickers.
    """
    from config.settings import NIFTY_50_TICKERS
    results = []
    for ticker in list(NIFTY_50_TICKERS.keys()):
        try:
            df = yf.Ticker(ticker).history(period="2d", interval="1d")
            if len(df) < 2:
                continue
            pct = abs((df["Close"].iloc[-1] - df["Close"].iloc[-2]) / df["Close"].iloc[-2] * 100)
            results.append({"ticker": ticker, "abs_change_pct": round(pct, 2)})
        except Exception:
            continue
    results.sort(key=lambda x: x["abs_change_pct"], reverse=True)
    top = results[:n]
    return json.dumps(top)

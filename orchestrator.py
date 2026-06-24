"""
Orchestrator: selects top NIFTY 50 movers, generates charts, runs the crew.
"""

import json
import logging
from datetime import datetime

import yfinance as yf

from config.settings import NIFTY_50_TICKERS, TOP_N_STOCKS, MIN_CONFIDENCE_THRESHOLD
from tools.market_data import get_technicals
from tools.chart_generator import generate_chart
from crews.trading_crew import run_stock_analysis

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


def _get_top_movers(n: int = TOP_N_STOCKS) -> list[dict]:
    """Return top N NIFTY 50 stocks ranked by abs(daily % change) × volume ratio."""
    results = []
    for ticker, name in NIFTY_50_TICKERS.items():
        try:
            df = yf.Ticker(ticker).history(period="5d", interval="1d")
            if len(df) < 2:
                continue
            close = df["Close"]
            vol   = df["Volume"]
            pct   = abs((close.iloc[-1] - close.iloc[-2]) / close.iloc[-2] * 100)
            vol_r = vol.iloc[-1] / (vol.rolling(5).mean().iloc[-1] or 1)
            score = pct * min(vol_r, 3)   # cap volume boost at 3×
            results.append({
                "ticker":  ticker,
                "name":    name,
                "pct":     round(pct, 2),
                "vol_r":   round(vol_r, 2),
                "score":   round(score, 3),
            })
        except Exception as e:
            log.warning(f"Skipping {ticker}: {e}")

    results.sort(key=lambda x: x["score"], reverse=True)
    top = results[:n]
    log.info(f"Top {n} movers: {[r['ticker'] for r in top]}")
    return top


def run_daily():
    """Main daily job: scan → chart → analyse → deliver."""
    log.info("=" * 60)
    log.info(f"NIFTY 50 Signal Agent — {datetime.now().strftime('%d %b %Y %H:%M IST')}")
    log.info("=" * 60)

    movers = _get_top_movers()
    if not movers:
        log.error("No movers found. Check internet / yfinance connectivity.")
        return

    for stock in movers:
        ticker = stock["ticker"]
        name   = stock["name"]
        log.info(f"\n▶ Analysing {name} ({ticker}) — {stock['pct']}% move, vol×{stock['vol_r']}")

        # 1. Generate chart BEFORE crew (so delivery agent has the path)
        log.info(f"  Generating chart…")
        chart_path = generate_chart(
            ticker=ticker,
            company_name=name,
            signal="PENDING",  # placeholder; delivery agent will reformat caption
            confidence=0,
        )
        if chart_path:
            log.info(f"  Chart saved: {chart_path}")
        else:
            log.warning(f"  Chart generation failed for {ticker}; will send text only.")

        # 2. Run the 7-agent crew
        try:
            log.info(f"  Running agent crew…")
            result = run_stock_analysis(
                ticker=ticker,
                company_name=name,
                chart_path=chart_path,
            )
            log.info(f"  ✓ Crew completed for {name}")
        except Exception as e:
            log.error(f"  Crew failed for {name}: {e}")

    log.info("\n✅ Daily run complete.")

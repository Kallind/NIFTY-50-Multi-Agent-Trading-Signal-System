"""News fetcher using yfinance (free, no API key needed)."""

import json
import yfinance as yf
from crewai.tools import tool


@tool("Get Stock News")
def get_stock_news(ticker: str) -> str:
    """
    Fetch the latest news headlines for an NSE stock ticker using yfinance.
    Returns up to 8 recent articles as a JSON string with title, publisher, and summary.
    """
    try:
        stock = yf.Ticker(ticker)
        raw_news = stock.news or []
        articles = []
        for item in raw_news[:8]:
            content = item.get("content", {})
            title     = content.get("title", item.get("title", ""))
            publisher = content.get("provider", {}).get("displayName", "") or item.get("publisher", "")
            summary   = content.get("summary", item.get("summary", ""))
            articles.append({
                "title":     title,
                "publisher": publisher,
                "summary":   summary[:300],
            })
        if not articles:
            return json.dumps({"headlines": [], "note": "No recent news found."})
        return json.dumps({"ticker": ticker, "headlines": articles})
    except Exception as e:
        return json.dumps({"error": str(e)})

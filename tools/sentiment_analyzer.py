"""Sentiment analysis using VADER (100% local, zero cost)."""

import json
from crewai.tools import tool
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()


@tool("Analyze News Sentiment")
def analyze_sentiment(news_json: str) -> str:
    """
    Takes a JSON string of news headlines (from get_stock_news tool) and
    runs VADER sentiment analysis on each title + summary.
    Returns overall sentiment score (-100 to +100), label, and per-article breakdown.
    """
    try:
        data = json.loads(news_json)
        headlines = data.get("headlines", [])
        if not headlines:
            return json.dumps({
                "overall_score": 0,
                "label": "NEUTRAL",
                "bullish_count": 0,
                "bearish_count": 0,
                "neutral_count": 0,
            })

        scores = []
        breakdown = []
        for h in headlines:
            text = f"{h.get('title', '')}. {h.get('summary', '')}"
            vs   = _analyzer.polarity_scores(text)
            compound = vs["compound"]  # -1 to +1
            scores.append(compound)
            label = "BULLISH" if compound > 0.05 else \
                    "BEARISH" if compound < -0.05 else "NEUTRAL"
            breakdown.append({"title": h.get("title", "")[:80], "score": round(compound, 3), "label": label})

        avg        = sum(scores) / len(scores)
        norm_score = round(avg * 100)   # -100 to +100
        overall    = "BULLISH" if norm_score > 10 else \
                     "BEARISH" if norm_score < -10 else "NEUTRAL"

        return json.dumps({
            "overall_score":  norm_score,
            "label":          overall,
            "bullish_count":  sum(1 for b in breakdown if b["label"] == "BULLISH"),
            "bearish_count":  sum(1 for b in breakdown if b["label"] == "BEARISH"),
            "neutral_count":  sum(1 for b in breakdown if b["label"] == "NEUTRAL"),
            "article_count":  len(breakdown),
            "breakdown":      breakdown[:5],
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

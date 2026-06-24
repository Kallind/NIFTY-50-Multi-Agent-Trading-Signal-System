"""Sentiment Analysis Agent."""
from crewai import Agent, LLM
from tools.news_fetcher import get_stock_news
from tools.sentiment_analyzer import analyze_sentiment

def create_sentiment_agent(llm: LLM) -> Agent:
    return Agent(
        role="Market Sentiment Specialist",
        goal=(
            "Quantify the overall market mood around an NSE stock by running "
            "NLP sentiment analysis on recent news and summarise the bull/bear balance."
        ),
        backstory=(
            "You are a quantitative researcher who built sentiment-based trading "
            "models for a leading Indian hedge fund. You use VADER NLP to score "
            "news articles and produce an aggregate sentiment reading from -100 "
            "(extreme fear) to +100 (extreme greed)."
        ),
        tools=[get_stock_news, analyze_sentiment],
        llm=llm,
        verbose=False,
        max_iter=4,
    )

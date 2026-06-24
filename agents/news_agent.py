"""News Analysis Agent."""
from crewai import Agent, LLM
from tools.news_fetcher import get_stock_news

def create_news_agent(llm: LLM) -> Agent:
    return Agent(
        role="Financial News Analyst",
        goal=(
            "Identify market-moving news events for NSE stocks, classify their "
            "expected impact, and summarise the key narrative."
        ),
        backstory=(
            "You are a Bloomberg-trained financial journalist who monitors Indian "
            "equity news in real time. You are skilled at separating signal from "
            "noise — identifying earnings surprises, regulatory changes, "
            "management announcements, and macro-economic events that genuinely "
            "affect stock prices."
        ),
        tools=[get_stock_news],
        llm=llm,
        verbose=False,
        max_iter=3,
    )

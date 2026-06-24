"""Technical Analysis Agent."""
from crewai import Agent
from crewai import LLM
from tools.market_data import get_technicals

def create_technical_agent(llm: LLM) -> Agent:
    return Agent(
        role="Senior Technical Analyst",
        goal=(
            "Analyse price action, momentum indicators, and volume patterns for "
            "Indian NSE stocks to determine short-term directional bias."
        ),
        backstory=(
            "You are a seasoned technical analyst with 15 years of experience on "
            "NSE/BSE markets. You specialise in multi-indicator confluence — "
            "combining RSI, MACD, Bollinger Bands, EMA crossovers and volume "
            "analysis to generate high-probability trade signals."
        ),
        tools=[get_technicals],
        llm=llm,
        verbose=False,
        max_iter=3,
    )

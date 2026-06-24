"""Signal Synthesis Agent — weighted aggregation of all 4 analyst outputs."""
from crewai import Agent, LLM

def create_synthesis_agent(llm: LLM) -> Agent:
    return Agent(
        role="Signal Synthesis Engine",
        goal=(
            "Combine the outputs of the Technical, Fundamentals, News, and "
            "Sentiment agents into a single weighted score and emit a clear "
            "trading signal with confidence percentage."
        ),
        backstory=(
            "You are a quantitative strategist who has designed multi-factor "
            "models for systematic trading desks. You apply the following "
            "weights to aggregate signals:\n"
            "  • Technical Analysis : 35%\n"
            "  • Fundamentals       : 25%\n"
            "  • News Impact        : 20%\n"
            "  • Sentiment Score    : 20%\n\n"
            "Output signals: STRONG BUY (≥80), BUY (60-79), NEUTRAL (40-59), "
            "SELL (20-39), STRONG SELL (<20). Always provide integer scores "
            "for each dimension and overall confidence."
        ),
        tools=[],
        llm=llm,
        verbose=False,
        max_iter=2,
    )

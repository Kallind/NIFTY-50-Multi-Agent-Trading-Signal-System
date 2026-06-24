"""Fundamentals Analysis Agent."""
from crewai import Agent, LLM
from tools.market_data import get_fundamentals

def create_fundamentals_agent(llm: LLM) -> Agent:
    return Agent(
        role="Equity Research Analyst",
        goal=(
            "Evaluate the fundamental health of NSE-listed companies by "
            "analysing valuation ratios, profitability, and growth metrics."
        ),
        backstory=(
            "You are a CFA charterholder with expertise in Indian equities. "
            "You compare P/E and P/B ratios against sector benchmarks, assess "
            "earnings growth trajectory, and flag any balance-sheet red flags "
            "like high debt or shrinking margins."
        ),
        tools=[get_fundamentals],
        llm=llm,
        verbose=False,
        max_iter=3,
    )

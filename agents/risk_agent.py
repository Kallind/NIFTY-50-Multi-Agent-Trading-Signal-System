"""Risk Management Agent — stop-loss, targets, and position sizing."""
from crewai import Agent, LLM

def create_risk_agent(llm: LLM) -> Agent:
    return Agent(
        role="Risk Manager",
        goal=(
            "Compute ATR-based stop-loss, two take-profit levels, and "
            "recommended position size for the synthesised signal."
        ),
        backstory=(
            "You are a professional risk manager with CFA and FRM qualifications. "
            "You follow these rules:\n"
            "  • Stop-loss  = entry − (ATR × 2.0)\n"
            "  • Target 1   = entry + (ATR × 3.0)\n"
            "  • Target 2   = entry + (ATR × 5.0)\n"
            "  • Position   = 2% of capital / (entry − stop-loss) in rupee terms\n"
            "Always express stop-loss and targets as both absolute price and "
            "percentage from entry. Flag if risk-reward is below 1.5."
        ),
        tools=[],
        llm=llm,
        verbose=False,
        max_iter=2,
    )

"""
CrewAI Crew definition for a single stock analysis run.
Pipeline: Technical → Fundamentals → News → Sentiment → Synthesis → Risk → Delivery
"""

from crewai import Crew, Task, Process, LLM
from agents import (
    create_technical_agent, create_fundamentals_agent,
    create_news_agent, create_sentiment_agent,
    create_synthesis_agent, create_risk_agent, create_delivery_agent,
)
from config.settings import LLM_MODEL, LLM_TEMPERATURE


def build_llm() -> LLM:
    return LLM(model=LLM_MODEL, temperature=LLM_TEMPERATURE)


def run_stock_analysis(ticker: str, company_name: str, chart_path: str = "") -> str:
    """
    Run the full 7-agent pipeline for a single stock.
    Returns the crew's final output string.
    """
    llm = build_llm()

    # ── Agents ────────────────────────────────────────────────────────────────
    tech_agent   = create_technical_agent(llm)
    fund_agent   = create_fundamentals_agent(llm)
    news_agent   = create_news_agent(llm)
    sent_agent   = create_sentiment_agent(llm)
    synth_agent  = create_synthesis_agent(llm)
    risk_agent   = create_risk_agent(llm)
    deliv_agent  = create_delivery_agent(llm)

    # ── Tasks ─────────────────────────────────────────────────────────────────
    tech_task = Task(
        description=(
            f"Analyse the technical indicators for {ticker} ({company_name}). "
            "Use the 'Get Technical Indicators' tool. Provide:\n"
            "1. Current trend direction (bullish/bearish/neutral)\n"
            "2. Key indicator readings (RSI, MACD, BB position, EMA alignment)\n"
            "3. Volume analysis\n"
            "4. Technical signal score: 0–100 (0=strong sell, 100=strong buy)\n"
            "5. One-line technical summary"
        ),
        expected_output=(
            "A structured report with: trend direction, RSI value, MACD status, "
            "EMA alignment, volume ratio, technical score (0-100), and summary."
        ),
        agent=tech_agent,
    )

    fund_task = Task(
        description=(
            f"Evaluate the fundamental health of {ticker} ({company_name}). "
            "Use the 'Get Stock Fundamentals' tool. Provide:\n"
            "1. Valuation assessment (P/E vs sector norms for India)\n"
            "2. Growth metrics (EPS growth, revenue growth)\n"
            "3. Balance sheet health (debt/equity, ROE)\n"
            "4. Fundamental score: 0–100\n"
            "5. One-line fundamental summary"
        ),
        expected_output=(
            "A report with P/E ratio assessment, growth metrics, debt level, "
            "fundamental score (0-100), and a summary sentence."
        ),
        agent=fund_agent,
    )

    news_task = Task(
        description=(
            f"Fetch and analyse recent news for {ticker} ({company_name}). "
            "Use the 'Get Stock News' tool. Provide:\n"
            "1. Top 3 most impactful headlines\n"
            "2. News impact classification (positive/negative/neutral)\n"
            "3. Any major catalysts (earnings, regulatory, M&A, macro)\n"
            "4. News score: 0–100\n"
            "5. One-line news summary"
        ),
        expected_output=(
            "A report listing top headlines, their impact, key catalysts, "
            "news score (0-100), and a summary."
        ),
        agent=news_agent,
    )

    sent_task = Task(
        description=(
            f"Measure market sentiment for {ticker} ({company_name}). "
            "Step 1: Use 'Get Stock News' to fetch headlines. "
            "Step 2: Pass the result to 'Analyze News Sentiment'. Provide:\n"
            "1. Overall sentiment score (-100 to +100)\n"
            "2. Bullish/bearish/neutral article counts\n"
            "3. Sentiment label (BULLISH/NEUTRAL/BEARISH)\n"
            "4. One-line sentiment summary"
        ),
        expected_output=(
            "Sentiment score (-100 to +100), label, article breakdown, "
            "and a one-line summary."
        ),
        agent=sent_agent,
    )

    synth_task = Task(
        description=(
            f"Synthesise all agent outputs for {ticker} ({company_name}) into a "
            "final trading signal. Apply weights: Technical 35%, Fundamentals 25%, "
            "News 20%, Sentiment 20%. Provide:\n"
            "1. Each agent's score (0-100)\n"
            "2. Weighted final score (0-100)\n"
            "3. Signal: STRONG BUY / BUY / NEUTRAL / SELL / STRONG SELL\n"
            "4. Confidence: percentage\n"
            "5. Key reasons (3 bullet points)"
        ),
        expected_output=(
            "JSON-like output with: tech_score, fund_score, news_score, sent_score, "
            "final_score, signal, confidence, and 3 key reasons."
        ),
        agent=synth_agent,
        context=[tech_task, fund_task, news_task, sent_task],
    )

    risk_task = Task(
        description=(
            f"Given the signal for {ticker} ({company_name}), compute risk levels. "
            "Use the ATR value from the technical analysis. Apply:\n"
            "  Stop-loss = entry - (ATR × 2.0)\n"
            "  Target 1  = entry + (ATR × 3.0)\n"
            "  Target 2  = entry + (ATR × 5.0)\n"
            "  Position size = 2% capital / (entry - stop-loss)\n"
            "Provide all prices in ₹ and percentage terms from entry."
        ),
        expected_output=(
            "Entry price, stop-loss (₹ and %), Target 1 (₹ and %), "
            "Target 2 (₹ and %), risk-reward ratio, position sizing note."
        ),
        agent=risk_agent,
        context=[tech_task, synth_task],
    )

    chart_context = f" The chart image has been saved at: {chart_path}" if chart_path else ""
    deliv_task = Task(
        description=(
            f"Format and send the complete Telegram alert for {ticker} ({company_name}).{chart_context}\n"
            "Use all context from previous agents. Format the message in HTML with emojis "
            "exactly as per your role instructions. "
            "Call 'Send Telegram Alert with Chart' with:\n"
            f"  - message: the fully formatted HTML alert\n"
            f"  - photo_path: '{chart_path}'"
        ),
        expected_output=(
            "Confirmation that the Telegram message was sent successfully, "
            "with the full message text echoed back."
        ),
        agent=deliv_agent,
        context=[tech_task, fund_task, news_task, sent_task, synth_task, risk_task],
    )

    # ── Crew ──────────────────────────────────────────────────────────────────
    crew = Crew(
        agents=[tech_agent, fund_agent, news_agent, sent_agent,
                synth_agent, risk_agent, deliv_agent],
        tasks=[tech_task, fund_task, news_task, sent_task,
               synth_task, risk_task, deliv_task],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()
    return str(result)

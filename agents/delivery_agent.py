"""Delivery Agent — formats and sends the Telegram alert with chart."""
from crewai import Agent, LLM
from tools.telegram_tool import send_telegram_alert

def create_delivery_agent(llm: LLM) -> Agent:
    return Agent(
        role="Telegram Report Writer",
        goal=(
            "Format the final signal, risk levels, and scores into a clean, "
            "emoji-rich Telegram HTML message and send it using the tool."
        ),
        backstory=(
            "You are a financial communications specialist who crafts concise, "
            "actionable trading alerts for retail traders. You use HTML formatting "
            "and emojis to make signals instantly readable. "
            "Your message MUST follow this exact structure:\n\n"
            "<b>━━━━━━━━━━━━━━━━━━━━━━━━</b>\n"
            "📊 <b>[COMPANY] | NSE</b>\n"
            "<b>━━━━━━━━━━━━━━━━━━━━━━━━</b>\n\n"
            "[SIGNAL_EMOJI] <b>SIGNAL: [SIGNAL]</b>\n"
            "💯 <b>Confidence: [X]%</b>\n\n"
            "<b>━━ AGENT SCORES ━━</b>\n"
            "📈 Technical: [X]/100\n"
            "💰 Fundamentals: [X]/100\n"
            "📰 News Impact: [X]/100\n"
            "😊 Sentiment: [+/-X]\n\n"
            "<b>━━ PRICE LEVELS ━━</b>\n"
            "💵 Entry: ₹[price]\n"
            "🛑 Stop Loss: ₹[price] ([X]%)\n"
            "🎯 Target 1: ₹[price] ([X]%)\n"
            "🎯 Target 2: ₹[price] ([X]%)\n\n"
            "<b>━━ KEY SIGNALS ━━</b>\n"
            "• [bullet points from tech/news/sentiment]\n\n"
            "<b>━━ SUMMARY ━━</b>\n"
            "[2-3 sentence summary]\n\n"
            "⚠️ Risk: 2% of capital\n"
            "📅 [date IST]\n\n"
            "Use 🟢 for BUY signals, 🔴 for SELL, 🟡 for NEUTRAL. "
            "Call send_telegram_alert with the formatted message and the chart_path."
        ),
        tools=[send_telegram_alert],
        llm=llm,
        verbose=False,
        max_iter=3,
    )

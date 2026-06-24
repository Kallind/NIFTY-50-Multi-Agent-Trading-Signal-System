# NIFTY 50 Signal Agent 📈

An **AI-powered multi-agent trading signal system** that analyzes India's top 50 stocks (NIFTY 50) and delivers actionable trading alerts via Telegram. Built with CrewAI and powered by Groq's free LLM API.

## 🎯 Overview

The system identifies the **top 5 daily movers** in the NIFTY 50 index, runs a sophisticated 7-agent analysis pipeline on each stock, and delivers refined trading signals with confidence levels directly to your Telegram. All completely **free to run**.

### What It Does

1. **Daily Market Scan** → Identifies top movers by absolute % change × volume ratio
2. **Chart Generation** → Creates technical analysis charts with key levels
3. **Multi-Agent Analysis** → 7 specialized AI agents evaluate each stock from different angles
4. **Risk Assessment** → Calculates position sizing, stop-loss, and take-profit levels
5. **Telegram Delivery** → Sends formatted alerts with confidence scores and chart images

## 🏗️ System Architecture

### The 7-Agent Pipeline

```
Technical Analyst
       ↓
Fundamentals Analyst
       ↓
News Researcher
       ↓
Sentiment Analyst
       ↓
Synthesis Agent (consolidates all inputs)
       ↓
Risk Manager
       ↓
Delivery Agent (formats & sends Telegram alert)
```

Each agent has specialized tools and domain expertise:

| Agent | Role | Key Responsibilities |
|-------|------|----------------------|
| **Technical** | Senior Technical Analyst | RSI, MACD, Bollinger Bands, EMA analysis; momentum & volume patterns |
| **Fundamentals** | Equity Research Analyst | P/E ratio, P/B ratio, earnings growth, balance sheet health |
| **News** | Market Correspondent | Recent company news, sector developments, corporate actions |
| **Sentiment** | Sentiment Analyst | Public sentiment analysis using VADER, news tone assessment |
| **Synthesis** | Investment Strategist | Consolidates all inputs into a unified thesis |
| **Risk** | Risk Manager | Position sizing, stop-loss (ATR × 2.0), take-profit (ATR × 3.0 & 5.0) |
| **Delivery** | Communications Officer | Formats alerts, generates Telegram message with metadata |

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- [Groq API Key](https://console.groq.com) (free tier available)
- [Telegram Bot Token](https://t.me/BotFather) and Chat ID
- Internet connection (for market data & news)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd nifty50-signal-agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create `.env` file**
   ```bash
   cp .env.example .env
   ```
   Fill in your credentials:
   ```
   GROQ_API_KEY=sk-xxxxx
   TELEGRAM_BOT_TOKEN=123456:ABCxyz
   TELEGRAM_CHAT_ID=987654321
   ```

4. **Run the system**

   **Option A: Run immediately (debug mode)**
   ```bash
   python main.py --now
   ```

   **Option B: Start the daily scheduler (9:30 AM IST)**
   ```bash
   python main.py
   ```
   The system will run daily at 09:30 IST (15 minutes after NSE market opens) and then every subsequent day at the same time.

## 📁 Project Structure

```
nifty50-signal-agent/
├── main.py                    # Entry point with scheduler
├── orchestrator.py            # Daily job orchestration
├── requirements.txt           # Python dependencies
│
├── agents/                    # 7 specialized agents
│   ├── technical_agent.py
│   ├── fundamentals_agent.py
│   ├── news_agent.py
│   ├── sentiment_agent.py
│   ├── synthesis_agent.py
│   ├── risk_agent.py
│   └── delivery_agent.py
│
├── crews/
│   └── trading_crew.py        # CrewAI crew definition & task pipeline
│
├── tools/                     # Data fetchers & processors
│   ├── market_data.py         # Technical indicators & fundamentals
│   ├── news_fetcher.py        # News from financial APIs
│   ├── sentiment_analyzer.py  # VADER sentiment analysis
│   ├── chart_generator.py     # mplfinance chart generation
│   └── telegram_tool.py       # Telegram message formatting & sending
│
├── config/
│   └── settings.py            # Centralized configuration
│
└── charts/                    # Generated chart images (output)
```

## ⚙️ Configuration

Edit [config/settings.py](config/settings.py) to customize:

### Stock Selection
```python
NIFTY_50_TICKERS = {...}  # Full NIFTY 50 watchlist
TOP_N_STOCKS = 5          # Analyze top 5 movers daily
```

### LLM
```python
LLM_MODEL = "groq/llama-3.3-70b-versatile"  # Free Groq model
LLM_TEMPERATURE = 0.1                        # Low randomness for consistency
```

### Risk Parameters
```python
MAX_RISK_PCT = 2.0                # Risk per trade as % of capital
STOP_LOSS_ATR_MULT = 2.0         # Stop loss = ATR × 2.0
TAKE_PROFIT_1_ATR_MULT = 3.0     # First TP = ATR × 3.0
TAKE_PROFIT_2_ATR_MULT = 5.0     # Second TP = ATR × 5.0
MIN_CONFIDENCE_THRESHOLD = 60     # Minimum confidence % to alert
```

### Schedule
```python
SCHEDULE_HOUR = 9                 # 09:30 IST (market open + 15 min)
SCHEDULE_MINUTE = 30
SCHEDULE_TZ = "Asia/Kolkata"
```

## 📊 Typical Workflow

```
Daily at 09:30 IST:
  ↓
  1. Fetch 5 days of OHLCV data for all 50 stocks
  2. Calculate % change × volume ratio for each
  3. Rank and select top 5 movers
  ↓
  For each of the top 5 stocks:
     ↓
     1. Generate technical chart (saved in charts/)
     2. Run 7-agent crew:
        • Technical agent analyzes indicators
        • Fundamentals agent checks ratios
        • News agent finds recent news
        • Sentiment agent scores sentiment
        • Synthesis agent creates unified thesis
        • Risk agent calculates position sizing
        • Delivery agent formats & sends Telegram
  ↓
  Log results and wait for next scheduled run
```

## 🔧 Dependencies

| Package | Purpose |
|---------|---------|
| **crewai** | Multi-agent orchestration framework |
| **langchain-groq** | Groq LLM integration |
| **yfinance** | Real-time stock data (OHLCV, fundamentals) |
| **pandas-ta** | Technical indicators (RSI, MACD, Bollinger Bands, etc.) |
| **mplfinance** | Candlestick chart generation |
| **matplotlib** | Chart visualization |
| **vaderSentiment** | Sentiment analysis |
| **python-telegram-bot** | Telegram integration |
| **apscheduler** | Job scheduling (cron-like) |
| **python-dotenv** | Environment variable loading |

## 🛠️ Development & Debugging

### Run a single analysis immediately
```bash
python main.py --now
```
Useful for testing agents, checking API connectivity, or validating changes.

### View logs
```bash
# Recent entries with timestamps
tail -f <logfile>
```

### Check environment variables
```bash
# Verify .env is loaded correctly
python -c "from dotenv import load_dotenv; load_dotenv(); import os; print(os.getenv('GROQ_API_KEY')[:10] + '***')"
```

### Common Issues

| Problem | Solution |
|---------|----------|
| `Missing GROQ_API_KEY` | Copy `.env.example` → `.env` and fill in your Groq API key |
| `yfinance timeout` | Retry manually or check internet; yfinance can be slow during market hours |
| `Telegram not sending` | Verify `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are correct |
| `No movers found` | Can happen during low-volatility days; system will retry next scheduled run |
| `Crew timeout` | Increase `max_iter` in agent definitions or reduce `TOP_N_STOCKS` |

## 🎓 How It Works: Example Output

When an alert is triggered, you receive a Telegram message like:

```
📊 NIFTY 50 SIGNAL — RELIANCE (RELIANCE.NS)

📈 TREND: Bullish
⚡ CONFIDENCE: 78%
📍 ENTRY: ₹2,850
🛑 STOP LOSS: ₹2,810
🎯 TAKE PROFIT 1: ₹2,920
🎯 TAKE PROFIT 2: ₹3,010
💰 RISK: 1.5% of capital

📋 KEY INSIGHTS:
• Technical: RSI 62 (overbought territory), MACD positive crossover
• Fundamental: P/E 23.5 (sector avg 24.2), earnings growing 12% YoY
• Sentiment: Positive (78% bullish mentions in recent news)
• Risk: 2x ATR stop, asymmetric risk/reward ratio

[Attached: Technical chart with trend lines & key levels]
```

## 📈 Performance & Metrics

- **Stocks Monitored:** 50 (NIFTY 50 index)
- **Daily Analysis:** Top 5 movers only (cost & speed optimization)
- **Agents per Stock:** 7 specialized agents
- **Execution Time:** ~30–90 seconds per stock (depends on API latency)
- **Cost:** $0 (uses Groq free tier)
- **Delivery:** Real-time Telegram alerts

## 🔐 Security Best Practices

- ✅ **Never commit `.env`** — use `.gitignore`
- ✅ **Rotate API keys regularly** (especially Telegram bot token)
- ✅ **Use environment variables** for all secrets
- ✅ **Limit Telegram chat to yourself** or trusted recipients
- ✅ **Monitor usage** to detect unauthorized access

## 📚 Resources

- [CrewAI Documentation](https://docs.crewai.com)
- [Groq API Docs](https://console.groq.com/docs)
- [yfinance Guide](https://yfinance.readthedocs.io/)
- [NSE/BSE Stock Ticker Format](https://www.nseindia.com/)

## 📝 License

This project is open-source. Use at your own discretion.

## ⚠️ Disclaimer

This system is for **informational and educational purposes only**. It is **not financial advice**. Always do your own due diligence before making investment decisions. Past performance does not guarantee future results. Use at your own risk.

---


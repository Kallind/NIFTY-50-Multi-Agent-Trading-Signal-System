"""Central configuration for the NIFTY 50 Signal Agent system."""

# ─── NIFTY 50 WATCHLIST ──────────────────────────────────────────────────────
NIFTY_50_TICKERS = {
    "RELIANCE.NS":   "Reliance Industries",
    "TCS.NS":        "Tata Consultancy Services",
    "HDFCBANK.NS":   "HDFC Bank",
    "BHARTIARTL.NS": "Bharti Airtel",
    "ICICIBANK.NS":  "ICICI Bank",
    "INFOSYS.NS":    "Infosys",
    "SBIN.NS":       "State Bank of India",
    "HINDUNILVR.NS": "Hindustan Unilever",
    "ITC.NS":        "ITC",
    "LT.NS":         "Larsen & Toubro",
    "KOTAKBANK.NS":  "Kotak Mahindra Bank",
    "AXISBANK.NS":   "Axis Bank",
    "BAJFINANCE.NS": "Bajaj Finance",
    "ASIANPAINT.NS": "Asian Paints",
    "MARUTI.NS":     "Maruti Suzuki",
    "NESTLEIND.NS":  "Nestle India",
    "WIPRO.NS":      "Wipro",
    "ULTRACEMCO.NS": "UltraTech Cement",
    "ADANIENT.NS":   "Adani Enterprises",
    "ONGC.NS":       "ONGC",
    "NTPC.NS":       "NTPC",
    "POWERGRID.NS":  "Power Grid Corp",
    "HCLTECH.NS":    "HCL Technologies",
    "M&M.NS":        "Mahindra & Mahindra",
    "TITAN.NS":      "Titan Company",
    "SUNPHARMA.NS":  "Sun Pharmaceutical",
    "TATAMOTORS.NS": "Tata Motors",
    "BAJAJFINSV.NS": "Bajaj Finserv",
    "ADANIPORTS.NS": "Adani Ports",
    "TATASTEEL.NS":  "Tata Steel",
    "JSWSTEEL.NS":   "JSW Steel",
    "HINDALCO.NS":   "Hindalco Industries",
    "COALINDIA.NS":  "Coal India",
    "BPCL.NS":       "BPCL",
    "INDUSINDBK.NS": "IndusInd Bank",
    "CIPLA.NS":      "Cipla",
    "DRREDDY.NS":    "Dr. Reddy's Lab",
    "DIVISLAB.NS":   "Divi's Lab",
    "EICHERMOT.NS":  "Eicher Motors",
    "HEROMOTOCO.NS": "Hero MotoCorp",
    "BRITANNIA.NS":  "Britannia Industries",
    "SBILIFE.NS":    "SBI Life Insurance",
    "HDFCLIFE.NS":   "HDFC Life Insurance",
    "APOLLOHOSP.NS": "Apollo Hospitals",
    "BAJAJ-AUTO.NS": "Bajaj Auto",
    "TECHM.NS":      "Tech Mahindra",
    "GRASIM.NS":     "Grasim Industries",
    "TATACONSUM.NS": "Tata Consumer Products",
    "LTIM.NS":       "LTIMindtree",
    "SHRIRAMFIN.NS": "Shriram Finance",
}

# Analyze top N movers each day (keeps LLM calls low)
TOP_N_STOCKS = 5

# ─── LLM (COST-FREE GROQ) ────────────────────────────────────────────────────
LLM_MODEL       = "groq/llama-3.3-70b-versatile"  # Free tier on Groq
LLM_TEMPERATURE = 0.1

# ─── RISK PARAMETERS ─────────────────────────────────────────────────────────
MAX_RISK_PCT              = 2.0   # % of capital per trade
STOP_LOSS_ATR_MULT        = 2.0
TAKE_PROFIT_1_ATR_MULT    = 3.0
TAKE_PROFIT_2_ATR_MULT    = 5.0
MIN_CONFIDENCE_THRESHOLD  = 60    # Skip alerts below this %

# ─── SCHEDULE (IST = UTC+5:30) ───────────────────────────────────────────────
SCHEDULE_HOUR   = 9    # 09:30 IST → just after NSE open (9:15 AM)
SCHEDULE_MINUTE = 30
SCHEDULE_TZ     = "Asia/Kolkata"

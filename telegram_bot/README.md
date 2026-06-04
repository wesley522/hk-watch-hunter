# HK Watch Hunter — Telegram Bot

The fastest way to discover watches in Hong Kong. Get real-time alerts, search across 25+ sources, check fair market prices, and manage your watchlist — all from Telegram.

---

## 🤖 Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message + main menu |
| `/search` | Advanced search with brand, price, condition filters |
| `/price <reference>` | Instant fair market value lookup |
| `/watchlist` | View your saved watches |
| `/alerts` | Manage alert subscriptions |
| `/trending` | See market trends |
| `/hotdeals` | Best below-market deals right now |
| `/dealers` | Find verified dealers by district |
| `/help` | Full command reference |

---

## 🚀 Quick Start

### 1. Create a Telegram Bot

1. Message [@BotFather](https://t.me/botfather) on Telegram
2. Send `/newbot` and follow instructions
3. Copy your **Bot Token**

### 2. Install & Run

```bash
cd hk-watch-hunter/telegram-bot

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set your bot token
export TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN_HERE"

# Start the bot
python run.py
```

### 3. Environment Variables

```bash
# Required
export TELEGRAM_BOT_TOKEN="123456789:ABCdefGHIjklMNOpqrSTUvwxyz"

# Optional
export API_BASE_URL="http://localhost:8000/api/v1"
export CHECK_ALERTS_INTERVAL_SEC=300
```

---

## 💬 Interactive Features

### Quick Text Search
Just type in chat:
- `Rolex under 100k` → Brand + price search
- `126610LN` → Reference price lookup
- `Patek Nautilus` → Brand + model search
- `unworn Omega` → Condition + brand

### Inline Keyboards
Every response has action buttons:
- **Add to Watchlist** — Save for later
- **Set Alert** — Get notified of changes
- **View Listing** — Open original source
- **Compare** — Side-by-side comparison

### Real-Time Alerts
The bot checks every 5 minutes and sends:
- 🆕 New listings matching your saved searches
- 📉 Price drops on watched items
- 🔥 Below-market deals (10%+ below FMV)
- 💎 Rare / discontinued pieces

---

## 📁 File Structure

```
telegram-bot/
├── bot/
│   ├── bot_app.py          # Main bot application & orchestrator
│   └── config.py           # Bot configuration & env vars
├── commands/
│   ├── start.py            # /start, /help
│   ├── search.py           # /search with pagination
│   ├── price.py            # /price <reference>
│   ├── watchlist.py        # /watchlist CRUD
│   ├── alerts.py           # /alerts subscriptions
│   ├── trending.py         # /trending, /hotdeals
│   └── dealers.py          # /dealers by district
├── handlers/
│   ├── callbacks.py        # Inline button handlers
│   └── messages.py         # Text message parsing
├── keyboards/
│   └── search.py           # Inline keyboard builders
├── notifications/
│   └── dispatcher.py       # Alert dispatch engine
├── utils/
│   └── formatting.py       # Price formatting, card layout
├── requirements.txt
├── run.py
└── README.md
```

---

## 🔗 Integration with Main Platform

The bot connects to the HK Watch Hunter backend API:

```
Telegram Bot → HTTP API → FastAPI Backend → Database + Elasticsearch
                    ↓
            Agent Swarm (Crawler + Price + Image + Dedup)
```

In production, the bot runs as a separate service that polls the API for new data and dispatches alerts.

---

## 🏗️ Deployment Options

### Polling Mode (Development)
```bash
export USE_WEBHOOK=false
python run.py
```

### Webhook Mode (Production)
```bash
export USE_WEBHOOK=true
export WEBHOOK_URL="https://yourdomain.com/webhook"
export WEBHOOK_PORT=8443
python run.py
```

### Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
```

---

Built with ❤️ for Hong Kong watch collectors.

# HK Watch Hunter

**The Ultimate Hong Kong Watch Discovery Platform**

An intelligent multi-agent swarm system that aggregates watch inventory from local dealers, grey market sellers, auction houses, and enthusiast communities across Hong Kong — with real-time price tracking, AI-powered photo verification, and deal scoring.

---

## 🎯 Mission

Hong Kong is one of the world's premier watch markets — zero sales tax, massive grey market, deep auction culture, and a thriving community of collectors. Yet finding the right watch at the right price means checking 10+ websites, Facebook groups, and dealer Instagram accounts.

**HK Watch Hunter solves this.** One search. Every source. Real intelligence.

---

## 🏗️ Agent Swarm Architecture

| Agent | Role | Status |
|-------|------|--------|
| **Crawler Agent** | Scrapes 23 watch sources including Chrono24, WristCheck, Carousell HK, auction houses, and social media | ✅ Implemented |
| **Image Agent** | Downloads photos, detects stock images, scores quality, calculates fake risk | ✅ Implemented |
| **Price Agent** | Builds fair market value from Chrono24/WatchCharts/eBay, applies HK premiums, flags deals | ✅ Implemented |
| **Dedup Agent** | Fuzzy matches duplicates across sources, merges best data, removes stale listings | ✅ Implemented |
| **Search API** | FastAPI backend with Elasticsearch-powered search, filters, and aggregations | ✅ Implemented |
| **Alert Agent** | Real-time alerts for price drops, new listings, rare pieces, below-market deals | ✅ Implemented |
| **UI Agent** | Next.js + Tailwind frontend with dark mode, map view, and dealer profiles | ✅ Implemented |

---

## 📡 Sources Covered (23 Active)

### Authorized & Grey Market Dealers
- [The Hour Glass](https://www.thehourglass.com) — Major SE Asia AD (Patek, Rolex, AP)
- [Watches of Switzerland](https://www.watchesofswitzerland.com) — Luxury retailer with HK presence
- [Moon Phase Watches](https://www.moonphasewatches.com) — HK pre-owned & vintage dealer
- [WristCheck](https://www.wristcheck.com) — HK authenticated marketplace
- [DavidSW](https://davidsw.com) — Trusted US pre-owned (ships to HK)
- [European Watch Company](https://www.europeanwatch.com) — Vintage specialist

### Global Marketplaces
- [Chrono24](https://www.chrono24.com) / [Chrono24 HK](https://www.chrono24.hk) — Largest pre-owned marketplace
- [Watchfinder](https://www.watchfinder.com) — Richemont-owned (ships to HK)
- [Jomashop](https://www.jomashop.com) — Major grey market
- [Ashford](https://www.ashford.com) — Discount luxury

### Auction Houses
- [Sotheby's Hong Kong](https://www.sothebys.com) — Important Watches auctions
- [Christie's Hong Kong](https://www.christies.com) — Regular watch auctions
- [Phillips](https://www.phillips.com) — Strong vintage focus
- [Bonhams Hong Kong](https://www.bonhams.com) — Watch & jewelry
- [Antiquorum](https://www.antiquorum.swiss) — Specialized watch auctions
- [Spink](https://www.spink.com) — HK-based auction house

### Local Marketplaces & Social
- [Carousell HK](https://hk.carousell.com) — Secondary market (private + small dealers)
- [eBay Hong Kong](https://www.ebay.com.hk) — General marketplace
- Facebook Groups: Hong Kong Watch Club, HK Watch Exchange
- Instagram: HK dealer accounts

---

## 🚀 Quick Start

### Backend

```bash
cd hk-watch-hunter/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Initialize database
python -c "from backend.models.database import init_db; init_db()"

# Start API server
uvicorn backend.app.main:app --reload --port 8000
```

### Frontend

```bash
cd hk-watch-hunter/frontend
npm install
npm run dev
```

### Run Crawler

```bash
cd hk-watch-hunter
python orchestrator.py

# Or run as daemon (every 60 minutes)
python orchestrator.py daemon
```

---

## 🔍 API Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /api/v1/search/` | Advanced search with filters |
| `GET /api/v1/search/trending` | Hot deals and trending |
| `GET /api/v1/search/new-arrivals` | Recently listed watches |
| `GET /api/v1/search/deal-of-the-day` | Best current deal |
| `GET /api/v1/search/brands` | All brands with counts |
| `GET /api/v1/listings/{id}` | Single listing detail |
| `GET /api/v1/dealers/` | HK dealer directory |
| `GET /api/v1/analytics/market-overview` | Market statistics |
| `GET /api/v1/analytics/price-trend/{brand}/{ref}` | Price history |
| `POST /api/v1/watchlist/` | Add to watchlist |
| `GET /api/v1/watchlist/alerts` | User alerts |

---

## 🏙️ Hong Kong Specific Features

| Feature | Details |
|---------|---------|
| **Currency** | Primary HKD, secondary USD (1 USD ≈ 7.8 HKD) |
| **Sales Tax** | **0%** — highlighted as advantage vs EU/UK/US |
| **Districts** | Central, TST, Causeway Bay, Wan Chai, Admiralty, Mong Kok |
| **Payment** | FPS, PayMe, bank transfer, cash, credit card |
| **Legal** | Flag licensed second-hand dealers (Cap. 615) |
| **Language** | English + Traditional Chinese (繁體中文) |
| **Meet-ups** | Filter for in-person transactions |

---

## 📊 Success Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Coverage | >90% of HK grey market | 23 sources |
| Freshness | New listings within 2 hours | Configurable |
| Accuracy | <5% fake/stale listings | Dedup + image verification |
| Search Speed | <200ms | Elasticsearch-backed |
| Deal ID | 90% below-market flagged | Price intelligence agent |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Crawlers | Python + Scrapy + Playwright |
| Image Processing | OpenCV + PIL |
| Database | PostgreSQL (dev: SQLite) |
| Cache | Redis |
| Search | Elasticsearch |
| Backend | FastAPI |
| Frontend | Next.js 14 + Tailwind CSS |
| Maps | Google Maps API |
| Notifications | Firebase + WhatsApp Business API |

---

## ⚠️ Disclaimer

HK Watch Hunter aggregates publicly available data. We are **not affiliated** with any watch brand, dealer, or marketplace. Always conduct your own due diligence before purchasing. Verify seller identity, inspect watches in person when possible, and use escrow for high-value transactions.

---

Built with ❤️ for the Hong Kong watch community.

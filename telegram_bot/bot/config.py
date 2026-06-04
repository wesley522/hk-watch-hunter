"""
HK Watch Hunter - Telegram Bot Configuration
"""

import os
from typing import List

class BotConfig:
    """Bot configuration loaded from environment variables."""
    
    # Telegram Bot Token (from @BotFather)
    BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    
    # Webhook or polling mode
    USE_WEBHOOK: bool = os.getenv("USE_WEBHOOK", "false").lower() == "true"
    WEBHOOK_URL: str = os.getenv("WEBHOOK_URL", "")
    WEBHOOK_PORT: int = int(os.getenv("WEBHOOK_PORT", "8443"))
    
    # Backend API
    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")
    API_TIMEOUT: int = 30
    
    # Bot settings
    RESULTS_PER_PAGE: int = 5
    MAX_WATCHLIST_ITEMS: int = 50
    MAX_ALERTS_PER_USER: int = 20
    
    # Admin users (Telegram user IDs)
    ADMIN_USER_IDS: List[int] = [
        int(x.strip()) for x in os.getenv("ADMIN_USER_IDS", "").split(",") if x.strip()
    ]
    
    # Feature flags
    ENABLE_ALERTS: bool = True
    ENABLE_WATCHLIST: bool = True
    ENABLE_DEALER_MAP: bool = True
    
    # Notifications
    CHECK_ALERTS_INTERVAL_SEC: int = 300  # Check every 5 minutes
    
    # HK-specific defaults
    DEFAULT_CURRENCY: str = "HKD"
    DEFAULT_MAX_PRICE_HKD: int = 5_000_000
    POPULAR_BRANDS: List[str] = [
        "Rolex", "Patek Philippe", "Audemars Piguet", "Omega",
        "Cartier", "TAG Heuer", "Breitling", "IWC", "Tudor", "Panerai",
        "Jaeger-LeCoultre", "Vacheron Constantin", "A. Lange & Söhne",
        "Richard Mille", "Hublot", "Zenith",
    ]
    
    HK_DISTRICTS: List[str] = [
        "Central", "Admiralty", "TST", "Causeway Bay",
        "Wan Chai", "Sheung Wan", "Mong Kok", "Kowloon",
    ]
    
    CONDITIONS: List[str] = ["unworn", "mint", "excellent", "good", "fair"]

config = BotConfig()

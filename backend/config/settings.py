from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # App
    APP_NAME: str = "HK Watch Hunter"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "sqlite:///./hk_watch_hunter.db"
    # For production: postgresql://user:pass@localhost/hkwatches
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Elasticsearch
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    ELASTICSEARCH_INDEX: str = "watch_listings"
    
    # Crawler
    CRAWLER_USER_AGENT: str = "HKWatchHunter-Bot/1.0 (+https://hkwatchhunter.com/bot)"
    CRAWLER_DELAY_MS: int = 2000
    CRAWLER_MAX_PAGES: int = 50
    CRAWLER_SOURCES: List[str] = [
        "wristcheck",
        "chrono24_hk",
        "carousell_hk",
        "facebook_groups",
        "instagram_hk",
        "moonphasewatches",
        "thehourglass",
        "watchesofswitzerland",
        "chrono24",
        "jomashop",
        "ashford",
        "watchfinder",
        "davidsw",
        "europeanwatch",
        "sothebys",
        "christies",
        "phillips",
        "bonhams",
        "antiquorum",
        "spink",
        "ebay_hk",
    ]
    
    # Price Intelligence
    PRICE_SOURCES: List[str] = ["chrono24", "watchcharts", "ebay_sold"]
    PRICE_UPDATE_INTERVAL_MIN: int = 60
    
    # Image
    IMAGE_TEMP_DIR: str = "./data/images"
    IMAGE_MIN_RESOLUTION: int = 800
    
    # Notifications
    FIREBASE_CREDENTIALS_PATH: str = ""
    WHATSAPP_BUSINESS_API_KEY: str = ""
    ALERT_CHECK_INTERVAL_MIN: int = 5
    
    # HK Specific
    DEFAULT_CURRENCY: str = "HKD"
    SECONDARY_CURRENCY: str = "USD"
    HK_LOCATIONS: List[str] = [
        "Central", "Admiralty", "Tsim Sha Tsui", "TST",
        "Causeway Bay", "CBW", "Wan Chai", "Sheung Wan",
        "Mong Kok", "Kowloon", "Hong Kong Island",
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

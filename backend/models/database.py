from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, JSON, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

from backend.config.settings import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class WatchListing(Base):
    __tablename__ = "watch_listings"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Source tracking
    source = Column(String(50), nullable=False, index=True)  # wristcheck, chrono24, carousell, etc.
    listing_url = Column(Text, nullable=False, unique=True)
    external_id = Column(String(255), nullable=True, index=True)  # ID from source
    scraped_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    is_stale = Column(Boolean, default=False)
    
    # Watch details
    brand = Column(String(100), nullable=False, index=True)
    model = Column(String(255), nullable=True)
    reference = Column(String(100), nullable=True, index=True)
    year = Column(Integer, nullable=True)
    serial = Column(String(100), nullable=True)
    condition = Column(String(50), nullable=True)  # unworn, mint, excellent, good, fair, poor
    box_papers = Column(Boolean, nullable=True)
    material = Column(String(50), nullable=True)  # steel, gold, platinum, titanium
    diameter_mm = Column(Float, nullable=True)
    dial_color = Column(String(50), nullable=True)
    bracelet = Column(String(50), nullable=True)
    movement = Column(String(50), nullable=True)  # automatic, manual, quartz
    complications = Column(JSON, default=list)  # ["chronograph", "date", "gmt"]
    limited_edition = Column(Boolean, default=False)
    discontinued = Column(Boolean, default=False)
    
    # Pricing (HKD primary)
    price_hkd = Column(Integer, nullable=True)
    price_usd = Column(Integer, nullable=True)
    original_retail_hkd = Column(Integer, nullable=True)
    
    # Market analysis
    fair_market_value_hkd = Column(Integer, nullable=True)
    deal_score = Column(Float, nullable=True)  # e.g. -12.5 = 12.5% below market
    deal_label = Column(String(50), nullable=True)  # "hot_deal", "fair", "above_market"
    price_history = Column(JSON, default=list)  # [{date, price_hkd, source}]
    
    # Photos & verification
    photos = Column(JSON, default=list)
    photo_quality_score = Column(Float, nullable=True)  # 0-100
    is_fake_flagged = Column(Boolean, default=False)
    fake_risk_score = Column(Float, nullable=True)  # 0-100
    uses_stock_photos = Column(Boolean, default=False)
    
    # Seller
    seller_name = Column(String(255), nullable=True)
    seller_type = Column(String(50), nullable=True)  # dealer, private, auction_house
    seller_verified = Column(Boolean, default=False)
    seller_location = Column(String(100), nullable=True)
    seller_rating = Column(Float, nullable=True)
    seller_reviews_count = Column(Integer, nullable=True)
    seller_phone = Column(String(50), nullable=True)
    seller_whatsapp = Column(String(50), nullable=True)
    seller_wechat = Column(String(50), nullable=True)
    seller_website = Column(Text, nullable=True)
    licensed_second_hand_dealer = Column(Boolean, default=False)  # 香港法例第615章
    
    # HK Specific
    location_district = Column(String(100), nullable=True, index=True)  # Central, TST, etc.
    payment_methods = Column(JSON, default=list)  # ["FPS", "PayMe", "bank_transfer", "cash", "credit_card"]
    meets_in_person = Column(Boolean, default=False)
    
    # Description & raw data
    description = Column(Text, nullable=True)
    description_zh = Column(Text, nullable=True)
    raw_data = Column(JSON, default=dict)
    
    # Deduplication
    canonical_id = Column(Integer, ForeignKey("watch_listings.id"), nullable=True)
    is_canonical = Column(Boolean, default=False)
    duplicate_sources = Column(JSON, default=list)
    
    # Relationships
    alerts = relationship("UserAlert", back_populates="listing")
    
    __table_args__ = (
        Index('idx_brand_ref', 'brand', 'reference'),
        Index('idx_price', 'price_hkd'),
        Index('idx_deal', 'deal_score'),
        Index('idx_location', 'location_district'),
    )

class PriceRecord(Base):
    __tablename__ = "price_records"
    
    id = Column(Integer, primary_key=True, index=True)
    brand = Column(String(100), nullable=False, index=True)
    reference = Column(String(100), nullable=False, index=True)
    source = Column(String(50), nullable=False)  # chrono24, watchcharts, ebay
    price_hkd = Column(Integer, nullable=False)
    price_usd = Column(Integer, nullable=True)
    condition = Column(String(50), nullable=True)
    sold_date = Column(DateTime, nullable=True)
    listing_url = Column(Text, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_price_ref', 'brand', 'reference', 'sold_date'),
    )

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    phone = Column(String(50), nullable=True)
    name = Column(String(255), nullable=True)
    preferred_currency = Column(String(10), default="HKD")
    preferred_language = Column(String(10), default="en")  # en, zh-hant
    created_at = Column(DateTime, default=datetime.utcnow)
    
    alerts = relationship("UserAlert", back_populates="user")
    watchlist = relationship("UserWatchlist", back_populates="user")

class UserAlert(Base):
    __tablename__ = "user_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    listing_id = Column(Integer, ForeignKey("watch_listings.id"), nullable=True)
    
    alert_type = Column(String(50), nullable=False)  # new_listing, price_drop, below_market, rare_piece
    alert_title = Column(String(255), nullable=False)
    alert_message = Column(Text, nullable=True)
    
    # Filter criteria for saved searches
    search_filters = Column(JSON, default=dict)
    threshold_percent = Column(Float, nullable=True)
    
    sent_at = Column(DateTime, nullable=True)
    read_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="alerts")
    listing = relationship("WatchListing", back_populates="alerts")

class UserWatchlist(Base):
    __tablename__ = "user_watchlist"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    listing_id = Column(Integer, ForeignKey("watch_listings.id"), nullable=False)
    notes = Column(Text, nullable=True)
    target_price_hkd = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="watchlist")
    listing = relationship("WatchListing")

class Dealer(Base):
    __tablename__ = "dealers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, index=True)
    
    dealer_type = Column(String(50), nullable=True)  # authorized_dealer, grey_market, pre_owned, auction_house
    website = Column(Text, nullable=True)
    instagram = Column(String(255), nullable=True)
    facebook = Column(String(255), nullable=True)
    
    address = Column(Text, nullable=True)
    district = Column(String(100), nullable=True)
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    
    phone = Column(String(50), nullable=True)
    whatsapp = Column(String(50), nullable=True)
    wechat = Column(String(50), nullable=True)
    
    rating = Column(Float, nullable=True)
    reviews_count = Column(Integer, default=0)
    licensed_second_hand_dealer = Column(Boolean, default=False)
    verified = Column(Boolean, default=False)
    
    description = Column(Text, nullable=True)
    brands_carried = Column(JSON, default=list)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    last_scraped = Column(DateTime, nullable=True)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

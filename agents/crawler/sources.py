"""
HK Watch Hunter - Crawler Sources Configuration
Defines all watch sources in Hong Kong with scraper metadata.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

class SourceType(str, Enum):
    DEALER = "dealer"
    MARKETPLACE = "marketplace"
    AUCTION_HOUSE = "auction_house"
    SOCIAL = "social"
    GREY_MARKET = "grey_market"

class SellerType(str, Enum):
    AUTHORIZED_DEALER = "authorized_dealer"
    GREY_MARKET_DEALER = "grey_market_dealer"
    PRE_OWNED_DEALER = "pre_owned_dealer"
    PRIVATE = "private"
    AUCTION_HOUSE = "auction_house"

@dataclass
class WatchSource:
    id: str
    name: str
    url: str
    source_type: SourceType
    seller_type: SellerType
    location: str
    district: str
    has_api: bool
    requires_auth: bool
    scrape_frequency_min: int
    active: bool
    notes: str
    brands: Optional[List[str]] = None
    payment_methods: Optional[List[str]] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "source_type": self.source_type.value,
            "seller_type": self.seller_type.value,
            "location": self.location,
            "district": self.district,
            "has_api": self.has_api,
            "requires_auth": self.requires_auth,
            "scrape_frequency_min": self.scrape_frequency_min,
            "active": self.active,
            "notes": self.notes,
            "brands": self.brands or [],
            "payment_methods": self.payment_methods or [],
        }

# All verified sources from research + additional HK-specific ones
SOURCES: Dict[str, WatchSource] = {
    # ===== AUTHORIZED & GREY MARKET DEALERS =====
    "thehourglass": WatchSource(
        id="thehourglass",
        name="The Hour Glass",
        url="https://www.thehourglass.com",
        source_type=SourceType.DEALER,
        seller_type=SellerType.AUTHORIZED_DEALER,
        location="Various HK boutiques",
        district="Central / TST",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=360,
        active=True,
        notes="Major SE Asia AD group. Patek, Rolex, AP, Omega, etc. Limited stock info online.",
        brands=["Patek Philippe", "Rolex", "Audemars Piguet", "Omega", "Cartier", "TAG Heuer"],
        payment_methods=["credit_card", "bank_transfer"],
    ),
    "watchesofswitzerland": WatchSource(
        id="watchesofswitzerland",
        name="Watches of Switzerland",
        url="https://www.watchesofswitzerland.com",
        source_type=SourceType.DEALER,
        seller_type=SellerType.AUTHORIZED_DEALER,
        location="HK boutiques",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=360,
        active=True,
        notes="Luxury watch retailer with HK presence. Rolex, Omega, Tudor.",
        brands=["Rolex", "Omega", "Tudor", "Breitling"],
        payment_methods=["credit_card", "bank_transfer"],
    ),
    "moonphasewatches": WatchSource(
        id="moonphasewatches",
        name="Moon Phase Watches",
        url="https://www.moonphasewatches.com",
        source_type=SourceType.DEALER,
        seller_type=SellerType.PRE_OWNED_DEALER,
        location="Hong Kong",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=120,
        active=True,
        notes="HK-based pre-owned and vintage watch dealer. Good for Rolex, Patek, AP.",
        brands=["Rolex", "Patek Philippe", "Audemars Piguet", "Omega", "Cartier"],
        payment_methods=["cash", "bank_transfer", "FPS", "PayMe"],
    ),
    "wristcheck": WatchSource(
        id="wristcheck",
        name="WristCheck",
        url="https://www.wristcheck.com",
        source_type=SourceType.MARKETPLACE,
        seller_type=SellerType.PRE_OWNED_DEALER,
        location="Hong Kong",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=60,
        active=True,
        notes="HK-based authenticated pre-owned watch marketplace. Growing fast.",
        brands=["Rolex", "Patek Philippe", "Audemars Piguet", "Omega", "Cartier", "IWC"],
        payment_methods=["credit_card", "bank_transfer"],
    ),
    
    # ===== GLOBAL PLATFORMS WITH HK SELLERS =====
    "chrono24": WatchSource(
        id="chrono24",
        name="Chrono24",
        url="https://www.chrono24.com",
        source_type=SourceType.MARKETPLACE,
        seller_type=SellerType.GREY_MARKET_DEALER,
        location="Global (HK sellers)",
        district="Various",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=60,
        active=True,
        notes="Largest global pre-owned watch marketplace. Filter for HK-based professional dealers.",
        payment_methods=["credit_card", "bank_transfer", "PayPal", "escrow"],
    ),
    "chrono24_hk": WatchSource(
        id="chrono24_hk",
        name="Chrono24 Hong Kong",
        url="https://www.chrono24.hk",
        source_type=SourceType.MARKETPLACE,
        seller_type=SellerType.GREY_MARKET_DEALER,
        location="Hong Kong",
        district="Various",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=60,
        active=True,
        notes="Chrono24 localized for HK. Many local dealers.",
        payment_methods=["credit_card", "bank_transfer", "PayPal", "escrow"],
    ),
    "watchfinder": WatchSource(
        id="watchfinder",
        name="Watchfinder",
        url="https://www.watchfinder.com",
        source_type=SourceType.MARKETPLACE,
        seller_type=SellerType.PRE_OWNED_DEALER,
        location="Global (ships to HK)",
        district="N/A",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=120,
        active=True,
        notes="Richemont-owned pre-owned marketplace. Ships to HK.",
        payment_methods=["credit_card", "bank_transfer"],
    ),
    "jomashop": WatchSource(
        id="jomashop",
        name="Jomashop",
        url="https://www.jomashop.com",
        source_type=SourceType.GREY_MARKET,
        seller_type=SellerType.GREY_MARKET_DEALER,
        location="USA (ships to HK)",
        district="N/A",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=240,
        active=True,
        notes="Major grey market dealer. Ships internationally to HK. No warranty from manufacturer.",
        payment_methods=["credit_card", "PayPal"],
    ),
    "ashford": WatchSource(
        id="ashford",
        name="Ashford",
        url="https://www.ashford.com",
        source_type=SourceType.GREY_MARKET,
        seller_type=SellerType.GREY_MARKET_DEALER,
        location="USA (ships to HK)",
        district="N/A",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=240,
        active=True,
        notes="Discount luxury watches. Ships to HK. Grey market.",
        payment_methods=["credit_card", "PayPal"],
    ),
    "davidsw": WatchSource(
        id="davidsw",
        name="DavidSW",
        url="https://davidsw.com",
        source_type=SourceType.DEALER,
        seller_type=SellerType.PRE_OWNED_DEALER,
        location="USA (ships to HK)",
        district="N/A",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=120,
        active=True,
        notes="Highly respected US pre-owned dealer. Ships internationally. Premium pricing but trusted.",
        payment_methods=["credit_card", "bank_transfer", "wire"],
    ),
    "europeanwatch": WatchSource(
        id="europeanwatch",
        name="European Watch Company",
        url="https://www.europeanwatch.com",
        source_type=SourceType.DEALER,
        seller_type=SellerType.PRE_OWNED_DEALER,
        location="USA (ships to HK)",
        district="N/A",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=120,
        active=True,
        notes="Boston-based vintage & pre-owned specialist. Ships globally.",
        payment_methods=["credit_card", "bank_transfer"],
    ),
    
    # ===== AUCTION HOUSES =====
    "sothebys": WatchSource(
        id="sothebys",
        name="Sotheby's Hong Kong",
        url="https://www.sothebys.com",
        source_type=SourceType.AUCTION_HOUSE,
        seller_type=SellerType.AUCTION_HOUSE,
        location="Hong Kong",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=720,
        active=True,
        notes="Major Important Watches auctions in HK. Register in advance.",
        payment_methods=["bank_transfer", "credit_card"],
    ),
    "christies": WatchSource(
        id="christies",
        name="Christie's Hong Kong",
        url="https://www.christies.com",
        source_type=SourceType.AUCTION_HOUSE,
        seller_type=SellerType.AUCTION_HOUSE,
        location="Hong Kong",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=720,
        active=True,
        notes="Regular Important Watches auctions in HK.",
        payment_methods=["bank_transfer", "credit_card"],
    ),
    "phillips": WatchSource(
        id="phillips",
        name="Phillips Watches",
        url="https://www.phillips.com",
        source_type=SourceType.AUCTION_HOUSE,
        seller_type=SellerType.AUCTION_HOUSE,
        location="Geneva/HK/NY",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=720,
        active=True,
        notes="Strong vintage watch focus. HK auctions several times a year.",
        payment_methods=["bank_transfer", "credit_card"],
    ),
    "bonhams": WatchSource(
        id="bonhams",
        name="Bonhams Hong Kong",
        url="https://www.bonhams.com",
        source_type=SourceType.AUCTION_HOUSE,
        seller_type=SellerType.AUCTION_HOUSE,
        location="Hong Kong",
        district="Admiralty",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=720,
        active=True,
        notes="Watch and jewelry auctions in HK.",
        payment_methods=["bank_transfer", "credit_card"],
    ),
    "antiquorum": WatchSource(
        id="antiquorum",
        name="Antiquorum",
        url="https://www.antiquorum.swiss",
        source_type=SourceType.AUCTION_HOUSE,
        seller_type=SellerType.AUCTION_HOUSE,
        location="Geneva",
        district="N/A",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=720,
        active=True,
        notes="Specialized watch auction house. International reach.",
        payment_methods=["bank_transfer", "credit_card"],
    ),
    "spink": WatchSource(
        id="spink",
        name="Spink",
        url="https://www.spink.com",
        source_type=SourceType.AUCTION_HOUSE,
        seller_type=SellerType.AUCTION_HOUSE,
        location="Hong Kong",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=720,
        active=True,
        notes="Stamps, coins, banknotes, medals and watches. HK office.",
        payment_methods=["bank_transfer"],
    ),
    
    # ===== LOCAL MARKETPLACES =====
    "carousell_hk": WatchSource(
        id="carousell_hk",
        name="Carousell Hong Kong",
        url="https://hk.carousell.com",
        source_type=SourceType.MARKETPLACE,
        seller_type=SellerType.PRIVATE,
        location="Hong Kong",
        district="Various",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=30,
        active=True,
        notes="Popular HK marketplace. Mix of private sellers and small dealers. Requires careful vetting.",
        payment_methods=["cash", "FPS", "PayMe", "bank_transfer"],
    ),
    "ebay_hk": WatchSource(
        id="ebay_hk",
        name="eBay Hong Kong",
        url="https://www.ebay.com.hk",
        source_type=SourceType.MARKETPLACE,
        seller_type=SellerType.GREY_MARKET_DEALER,
        location="Hong Kong",
        district="Various",
        has_api=True,
        requires_auth=False,
        scrape_frequency_min=120,
        active=True,
        notes="eBay HK site. Many watch dealers. Use eBay API for better scraping.",
        payment_methods=["PayPal", "credit_card"],
    ),
    
    # ===== SOCIAL / COMMUNITY =====
    "facebook_hk_watch_club": WatchSource(
        id="facebook_hk_watch_club",
        name="Hong Kong Watch Club (Facebook)",
        url="https://www.facebook.com/groups/hongkongwatchclub",
        source_type=SourceType.SOCIAL,
        seller_type=SellerType.PRIVATE,
        location="Hong Kong",
        district="Various",
        has_api=False,
        requires_auth=True,
        scrape_frequency_min=30,
        active=True,
        notes="Private Facebook group. Requires membership. Hot deals appear here first.",
        payment_methods=["cash", "FPS", "PayMe", "bank_transfer"],
    ),
    "facebook_hk_watch_exchange": WatchSource(
        id="facebook_hk_watch_exchange",
        name="HK Watch Exchange (Facebook)",
        url="https://www.facebook.com/groups/hkwatchexchange",
        source_type=SourceType.SOCIAL,
        seller_type=SellerType.PRIVATE,
        location="Hong Kong",
        district="Various",
        has_api=False,
        requires_auth=True,
        scrape_frequency_min=30,
        active=True,
        notes="Private Facebook group for buying/selling watches in HK.",
        payment_methods=["cash", "FPS", "PayMe", "bank_transfer"],
    ),
    "instagram_hk": WatchSource(
        id="instagram_hk",
        name="Instagram HK Dealers",
        url="https://www.instagram.com",
        source_type=SourceType.SOCIAL,
        seller_type=SellerType.PRIVATE,
        location="Hong Kong",
        district="Various",
        has_api=False,
        requires_auth=True,
        scrape_frequency_min=60,
        active=True,
        notes="HK dealer accounts posting watches. Manual curation or API scraping.",
        payment_methods=["cash", "FPS", "PayMe", "bank_transfer"],
    ),
    
    # ===== ADDITIONAL HK DEALERS =====
    "kenwatches": WatchSource(
        id="kenwatches",
        name="Ken Watches",
        url="https://www.kenwatches.com",
        source_type=SourceType.DEALER,
        seller_type=SellerType.PRE_OWNED_DEALER,
        location="Hong Kong",
        district="TST",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=120,
        active=True,
        notes="Well-known HK pre-owned dealer. Popular with locals.",
        brands=["Rolex", "Patek Philippe", "Audemars Piguet", "Omega"],
        payment_methods=["cash", "bank_transfer", "FPS", "PayMe"],
    ),
    "watchbox_hk": WatchSource(
        id="watchbox_hk",
        name="WatchBox Hong Kong",
        url="https://www.thewatchbox.com",
        source_type=SourceType.DEALER,
        seller_type=SellerType.PRE_OWNED_DEALER,
        location="Hong Kong",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=120,
        active=True,
        notes="Global pre-owned watch dealer with HK office/boutique.",
        payment_methods=["credit_card", "bank_transfer"],
    ),
    "the1916company": WatchSource(
        id="the1916company",
        name="The 1916 Company",
        url="https://www.the1916company.com",
        source_type=SourceType.DEALER,
        seller_type=SellerType.PRE_OWNED_DEALER,
        location="Hong Kong",
        district="Central",
        has_api=False,
        requires_auth=False,
        scrape_frequency_min=120,
        active=True,
        notes="HK-based luxury watch dealer. Rolex, Patek, AP specialists.",
        brands=["Rolex", "Patek Philippe", "Audemars Piguet"],
        payment_methods=["cash", "bank_transfer", "FPS"],
    ),
}

def get_active_sources() -> Dict[str, WatchSource]:
    """Return only currently active sources."""
    return {k: v for k, v in SOURCES.items() if v.active}

def get_sources_by_district(district: str) -> List[WatchSource]:
    """Return sources in a specific HK district."""
    return [s for s in get_active_sources().values() if district.lower() in s.district.lower()]

def get_sources_by_type(source_type: SourceType) -> List[WatchSource]:
    """Return sources by type."""
    return [s for s in get_active_sources().values() if s.source_type == source_type]

def get_hk_local_sources() -> List[WatchSource]:
    """Return sources physically located in Hong Kong."""
    hk_keywords = ["hong kong", "hk", "central", "tst", "tsim sha tsui", "causeway bay", "wan chai"]
    return [
        s for s in get_active_sources().values()
        if any(kw in s.location.lower() or kw in s.district.lower() for kw in hk_keywords)
    ]

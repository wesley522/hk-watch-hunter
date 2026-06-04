"""Seed the database with demo watch listings and dealers."""

from datetime import datetime
from sqlalchemy.orm import Session
from backend.models.database import WatchListing, Dealer, init_db, SessionLocal, engine
from backend.models.database import Base

PHOTOS = [
    'https://images.unsplash.com/photo-1523170335258-f5ed11844a49?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1548171915-e79a380a2a4b?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1526045431048-f857369baa09?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1587836374828-4dbafa94cf0e?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1522312346375-d1a52e2b99b3?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1614164185128-e4ec99c436d7?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1612817159949-195b6eb9e31a?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1539874754764-5a96559165b0?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1585123334904-845d60e97b29?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1605100804763-247f67b3557e?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1507679799987-c73779587ccf?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1623998021450-85c29c644e0d?w=600&h=450&fit=crop',
    'https://images.unsplash.com/photo-1594576722512-582bcd46fba3?w=600&h=450&fit=crop',
]

LISTINGS_DATA = [
    # Rolex
    {"id": 1, "source": "chrono24", "brand": "Rolex", "model": "Submariner Date", "reference": "126610LN", "price_hkd": 75000, "price_usd": 9600, "condition": "excellent", "deal_label": "hot_deal", "deal_score": -12.5, "fair_market_value_hkd": 85000, "photo_idx": 0, "district": "Central", "seller": "HK Luxury Time", "verified": True, "licensed": True, "box": True},
    {"id": 2, "source": "watchesofswitzerland", "brand": "Rolex", "model": "GMT-Master II Batman", "reference": "126710BLNR", "price_hkd": 105000, "price_usd": 13460, "condition": "unworn", "deal_label": "fair_price", "deal_score": 0.0, "fair_market_value_hkd": 105000, "photo_idx": 5, "district": "Central", "seller": "Watches of Switzerland", "verified": True, "licensed": True, "box": True},
    {"id": 11, "source": "carousell_hk", "brand": "Rolex", "model": "Datejust 41 Blue", "reference": "126334", "price_hkd": 58000, "price_usd": 7430, "condition": "mint", "deal_label": "good_deal", "deal_score": -8.0, "fair_market_value_hkd": 63000, "photo_idx": 3, "district": "TST", "seller": "Watch Collector HK", "verified": True, "licensed": False, "box": True},
    {"id": 12, "source": "moonphasewatches", "brand": "Rolex", "model": "Daytona Panda", "reference": "116500LN", "price_hkd": 185000, "price_usd": 23700, "condition": "unworn", "deal_label": "hot_deal", "deal_score": -15.0, "fair_market_value_hkd": 218000, "photo_idx": 6, "district": "Causeway Bay", "seller": "Moon Phase Watches", "verified": True, "licensed": True, "box": True},
    {"id": 13, "source": "chrono24", "brand": "Rolex", "model": "Explorer I", "reference": "124270", "price_hkd": 42000, "price_usd": 5380, "condition": "excellent", "deal_label": "good_deal", "deal_score": -10.5, "fair_market_value_hkd": 47000, "photo_idx": 9, "district": "Wan Chai", "seller": "European Watch Co.", "verified": True, "licensed": True, "box": False},
    {"id": 14, "source": "wristcheck", "brand": "Rolex", "model": "Day-Date 40 Green", "reference": "228235", "price_hkd": 320000, "price_usd": 41000, "condition": "mint", "deal_label": "fair_price", "deal_score": -2.0, "fair_market_value_hkd": 327000, "photo_idx": 10, "district": "Central", "seller": "WristCheck", "verified": True, "licensed": False, "box": True},
    {"id": 15, "source": "carousell_hk", "brand": "Rolex", "model": "Oyster Perpetual 36 Turquoise", "reference": "126000", "price_hkd": 68000, "price_usd": 8710, "condition": "good", "deal_label": "hot_deal", "deal_score": -18.0, "fair_market_value_hkd": 83000, "photo_idx": 1, "district": "Mong Kok", "seller": "Private Seller", "verified": False, "licensed": False, "box": False},
    {"id": 16, "source": "thehourglass", "brand": "Rolex", "model": "Yacht-Master 40", "reference": "126622", "price_hkd": 88000, "price_usd": 11280, "condition": "excellent", "deal_label": "good_deal", "deal_score": -7.5, "fair_market_value_hkd": 95000, "photo_idx": 4, "district": "Admiralty", "seller": "The Hour Glass", "verified": True, "licensed": True, "box": True},
    {"id": 17, "source": "sothebys", "brand": "Rolex", "model": "Paul Newman Daytona", "reference": "6239", "price_hkd": 2800000, "price_usd": 358900, "condition": "good", "deal_label": "fair_price", "deal_score": 0.0, "fair_market_value_hkd": 2800000, "photo_idx": 12, "district": "Central", "seller": "Sotheby's Hong Kong", "verified": True, "licensed": True, "box": False},
    # Patek Philippe
    {"id": 3, "source": "wristcheck", "brand": "Patek Philippe", "model": "Nautilus Blue", "reference": "5711/1A", "price_hkd": 3200000, "price_usd": 410000, "condition": "unworn", "deal_label": "fair_price", "deal_score": 2.0, "fair_market_value_hkd": 3150000, "photo_idx": 1, "district": "TST", "seller": "WristCheck", "verified": True, "licensed": False, "box": True},
    {"id": 18, "source": "christies", "brand": "Patek Philippe", "model": "Aquanaut 5167A", "reference": "5167A-001", "price_hkd": 380000, "price_usd": 48700, "condition": "excellent", "deal_label": "good_deal", "deal_score": -6.0, "fair_market_value_hkd": 405000, "photo_idx": 2, "district": "Central", "seller": "Christie's", "verified": True, "licensed": True, "box": True},
    {"id": 19, "source": "chrono24", "brand": "Patek Philippe", "model": "Calatrava 5196", "reference": "5196G-001", "price_hkd": 168000, "price_usd": 21530, "condition": "mint", "deal_label": "fair_price", "deal_score": -1.5, "fair_market_value_hkd": 170500, "photo_idx": 7, "district": "Sheung Wan", "seller": "Prestige Time HK", "verified": True, "licensed": True, "box": True},
    {"id": 20, "source": "phillips", "brand": "Patek Philippe", "model": "Annual Calendar 5205", "reference": "5205G-013", "price_hkd": 245000, "price_usd": 31400, "condition": "unworn", "deal_label": "hot_deal", "deal_score": -12.0, "fair_market_value_hkd": 278000, "photo_idx": 11, "district": "Central", "seller": "Phillips Watches", "verified": True, "licensed": True, "box": True},
    {"id": 21, "source": "carousell_hk", "brand": "Patek Philippe", "model": "Twenty~4 Rose Gold", "reference": "7300/1200R-010", "price_hkd": 195000, "price_usd": 25000, "condition": "excellent", "deal_label": "good_deal", "deal_score": -9.0, "fair_market_value_hkd": 214000, "photo_idx": 13, "district": "Causeway Bay", "seller": "Luxury Resale HK", "verified": True, "licensed": False, "box": True},
    # Audemars Piguet
    {"id": 9, "source": "wristcheck", "brand": "Audemars Piguet", "model": "Royal Oak Blue", "reference": "15500ST", "price_hkd": 420000, "price_usd": 53800, "condition": "excellent", "deal_label": "fair_price", "deal_score": -5.0, "fair_market_value_hkd": 442000, "photo_idx": 9, "district": "Central", "seller": "WristCheck", "verified": True, "licensed": False, "box": True},
    {"id": 22, "source": "chrono24", "brand": "Audemars Piguet", "model": "Royal Oak Offshore Diver", "reference": "15710ST", "price_hkd": 155000, "price_usd": 19860, "condition": "mint", "deal_label": "hot_deal", "deal_score": -14.0, "fair_market_value_hkd": 180000, "photo_idx": 0, "district": "TST", "seller": "AP House HK", "verified": True, "licensed": True, "box": True},
    {"id": 23, "source": "bonhams", "brand": "Audemars Piguet", "model": "Code 11.59 Selfwinding", "reference": "15210OR", "price_hkd": 128000, "price_usd": 16400, "condition": "unworn", "deal_label": "good_deal", "deal_score": -8.5, "fair_market_value_hkd": 140000, "photo_idx": 8, "district": "Central", "seller": "Bonhams Hong Kong", "verified": True, "licensed": True, "box": True},
    # Omega
    {"id": 24, "source": "thehourglass", "brand": "Omega", "model": "Seamaster Diver 300M", "reference": "210.30.42.20.01.001", "price_hkd": 28000, "price_usd": 3590, "condition": "excellent", "deal_label": "hot_deal", "deal_score": -16.0, "fair_market_value_hkd": 33500, "photo_idx": 5, "district": "Admiralty", "seller": "The Hour Glass", "verified": True, "licensed": True, "box": True},
    {"id": 25, "source": "chrono24", "brand": "Omega", "model": "Constellation Globemaster", "reference": "130.33.39.21.03.001", "price_hkd": 32000, "price_usd": 4100, "condition": "mint", "deal_label": "good_deal", "deal_score": -10.0, "fair_market_value_hkd": 35500, "photo_idx": 14, "district": "Wan Chai", "seller": "Omega Boutique HK", "verified": True, "licensed": True, "box": True},
    {"id": 26, "source": "moonphasewatches", "brand": "Omega", "model": "De Ville Prestige", "reference": "424.13.40.20.02.001", "price_hkd": 14500, "price_usd": 1860, "condition": "good", "deal_label": "hot_deal", "deal_score": -22.0, "fair_market_value_hkd": 18600, "photo_idx": 15, "district": "Central", "seller": "Moon Phase Watches", "verified": True, "licensed": True, "box": False},
    {"id": 27, "source": "carousell_hk", "brand": "Omega", "model": "Aqua Terra 150M", "reference": "220.10.41.21.03.004", "price_hkd": 22000, "price_usd": 2820, "condition": "excellent", "deal_label": "good_deal", "deal_score": -12.0, "fair_market_value_hkd": 25000, "photo_idx": 6, "district": "Mong Kok", "seller": "Private Seller", "verified": False, "licensed": False, "box": False},
    {"id": 28, "source": "carousell_hk", "brand": "Omega", "model": "Speedmaster Moonwatch", "reference": "310.30.42.50.01.001", "price_hkd": 38000, "price_usd": 4870, "condition": "good", "deal_label": "good_deal", "deal_score": -8.0, "fair_market_value_hkd": 42000, "photo_idx": 3, "district": "Causeway Bay", "seller": "WatchFan HK", "verified": False, "licensed": False, "box": False},
    # Tudor
    {"id": 4, "source": "chrono24", "brand": "Tudor", "model": "Black Bay 58", "reference": "M79030N", "price_hkd": 22000, "price_usd": 2820, "condition": "unworn", "deal_label": "hot_deal", "deal_score": -15.8, "fair_market_value_hkd": 26000, "photo_idx": 4, "district": "Wan Chai", "seller": "Moon Phase Watches", "verified": True, "licensed": True, "box": True},
    {"id": 29, "source": "watchesofswitzerland", "brand": "Tudor", "model": "Black Bay Chrono", "reference": "M79360N", "price_hkd": 32000, "price_usd": 4100, "condition": "mint", "deal_label": "good_deal", "deal_score": -9.0, "fair_market_value_hkd": 35200, "photo_idx": 10, "district": "Central", "seller": "Watches of Switzerland", "verified": True, "licensed": True, "box": True},
    {"id": 30, "source": "carousell_hk", "brand": "Tudor", "model": "Pelagos 39 Titanium", "reference": "M25407N", "price_hkd": 26000, "price_usd": 3330, "condition": "excellent", "deal_label": "fair_price", "deal_score": -3.5, "fair_market_value_hkd": 27000, "photo_idx": 12, "district": "TST", "seller": "Dive Watch HK", "verified": True, "licensed": False, "box": True},
    # Cartier
    {"id": 7, "source": "moonphasewatches", "brand": "Cartier", "model": "Santos Large", "reference": "WSSA0030", "price_hkd": 58000, "price_usd": 7430, "condition": "mint", "deal_label": "fair_price", "deal_score": -1.5, "fair_market_value_hkd": 58900, "photo_idx": 7, "district": "Central", "seller": "Moon Phase Watches", "verified": True, "licensed": True, "box": True},
    {"id": 31, "source": "chrono24", "brand": "Cartier", "model": "Tank Must Large", "reference": "WSTA0055", "price_hkd": 22000, "price_usd": 2820, "condition": "unworn", "deal_label": "hot_deal", "deal_score": -18.0, "fair_market_value_hkd": 26800, "photo_idx": 13, "district": "Sheung Wan", "seller": "Cartier Resale HK", "verified": True, "licensed": True, "box": True},
    {"id": 32, "source": "wristcheck", "brand": "Cartier", "model": "Ballon Bleu 42mm", "reference": "W69012Z4", "price_hkd": 28000, "price_usd": 3590, "condition": "good", "deal_label": "good_deal", "deal_score": -11.0, "fair_market_value_hkd": 31500, "photo_idx": 1, "district": "Causeway Bay", "seller": "WristCheck", "verified": True, "licensed": False, "box": False},
    {"id": 33, "source": "carousell_hk", "brand": "Cartier", "model": "Panthere Medium", "reference": "WSPN0007", "price_hkd": 38000, "price_usd": 4870, "condition": "excellent", "deal_label": "fair_price", "deal_score": -2.0, "fair_market_value_hkd": 38800, "photo_idx": 11, "district": "Wan Chai", "seller": "Fashion Watch HK", "verified": False, "licensed": False, "box": True},
    # IWC
    {"id": 6, "source": "chrono24", "brand": "IWC", "model": "Pilot's Watch Chronograph", "reference": "IW377710", "price_hkd": 32000, "price_usd": 4100, "condition": "excellent", "deal_label": "good_deal", "deal_score": -10.0, "fair_market_value_hkd": 35500, "photo_idx": 6, "district": "Central", "seller": "European Watch Co.", "verified": True, "licensed": True, "box": True},
    {"id": 34, "source": "thehourglass", "brand": "IWC", "model": "Portugieser Automatic 40", "reference": "IW358303", "price_hkd": 48000, "price_usd": 6150, "condition": "mint", "deal_label": "good_deal", "deal_score": -8.0, "fair_market_value_hkd": 52200, "photo_idx": 14, "district": "Admiralty", "seller": "The Hour Glass", "verified": True, "licensed": True, "box": True},
    {"id": 35, "source": "chrono24", "brand": "IWC", "model": "Big Pilot 43", "reference": "IW329301", "price_hkd": 52000, "price_usd": 6660, "condition": "unworn", "deal_label": "fair_price", "deal_score": -1.0, "fair_market_value_hkd": 52600, "photo_idx": 0, "district": "TST", "seller": "IWC Boutique HK", "verified": True, "licensed": True, "box": True},
    # TAG Heuer
    {"id": 8, "source": "carousell_hk", "brand": "TAG Heuer", "model": "Carrera Chronograph", "reference": "CBN2A1A", "price_hkd": 28000, "price_usd": 3590, "condition": "good", "deal_label": "good_deal", "deal_score": -12.0, "fair_market_value_hkd": 31800, "photo_idx": 8, "district": "TST", "seller": "Private Seller", "verified": False, "licensed": False, "box": False},
    {"id": 36, "source": "watchesofswitzerland", "brand": "TAG Heuer", "model": "Aquaracer Professional 300", "reference": "WBP201A", "price_hkd": 18500, "price_usd": 2370, "condition": "excellent", "deal_label": "hot_deal", "deal_score": -20.0, "fair_market_value_hkd": 23100, "photo_idx": 5, "district": "Central", "seller": "Watches of Switzerland", "verified": True, "licensed": True, "box": True},
    {"id": 37, "source": "chrono24", "brand": "TAG Heuer", "model": "Monaco Gulf Edition", "reference": "CAW211R", "price_hkd": 42000, "price_usd": 5380, "condition": "mint", "deal_label": "fair_price", "deal_score": -3.0, "fair_market_value_hkd": 43300, "photo_idx": 2, "district": "Causeway Bay", "seller": "Racing Watches HK", "verified": True, "licensed": True, "box": True},
    # Panerai
    {"id": 10, "source": "chrono24", "brand": "Panerai", "model": "Luminor Marina", "reference": "PAM01312", "price_hkd": 48000, "price_usd": 6150, "condition": "mint", "deal_label": "good_deal", "deal_score": -8.5, "fair_market_value_hkd": 52500, "photo_idx": 2, "district": "Wan Chai", "seller": "HK Watch Exchange", "verified": True, "licensed": True, "box": True},
    {"id": 38, "source": "moonphasewatches", "brand": "Panerai", "model": "Submersible 42mm", "reference": "PAM01223", "price_hkd": 58000, "price_usd": 7430, "condition": "excellent", "deal_label": "good_deal", "deal_score": -10.0, "fair_market_value_hkd": 64500, "photo_idx": 9, "district": "Central", "seller": "Moon Phase Watches", "verified": True, "licensed": True, "box": True},
    {"id": 39, "source": "carousell_hk", "brand": "Panerai", "model": "Radiomir 1940", "reference": "PAM00514", "price_hkd": 35000, "price_usd": 4480, "condition": "good", "deal_label": "hot_deal", "deal_score": -15.0, "fair_market_value_hkd": 41200, "photo_idx": 15, "district": "Mong Kok", "seller": "Private Seller", "verified": False, "licensed": False, "box": False},
    # Breitling
    {"id": 40, "source": "chrono24", "brand": "Breitling", "model": "Navitimer B01 43", "reference": "AB0138241B1P1", "price_hkd": 48000, "price_usd": 6150, "condition": "mint", "deal_label": "good_deal", "deal_score": -9.0, "fair_market_value_hkd": 52800, "photo_idx": 3, "district": "TST", "seller": "Breitling Boutique", "verified": True, "licensed": True, "box": True},
    {"id": 41, "source": "watchesofswitzerland", "brand": "Breitling", "model": "Superocean 42", "reference": "A17375E71G1S1", "price_hkd": 22000, "price_usd": 2820, "condition": "unworn", "deal_label": "hot_deal", "deal_score": -18.0, "fair_market_value_hkd": 26800, "photo_idx": 10, "district": "Central", "seller": "Watches of Switzerland", "verified": True, "licensed": True, "box": True},
    # Jaeger-LeCoultre
    {"id": 42, "source": "wristcheck", "brand": "Jaeger-LeCoultre", "model": "Reverso Classic Medium", "reference": "Q2548440", "price_hkd": 52000, "price_usd": 6660, "condition": "excellent", "deal_label": "good_deal", "deal_score": -11.0, "fair_market_value_hkd": 58500, "photo_idx": 11, "district": "Central", "seller": "WristCheck", "verified": True, "licensed": False, "box": True},
    {"id": 43, "source": "chrono24", "brand": "Jaeger-LeCoultre", "model": "Master Ultra Thin Moon", "reference": "Q1368420", "price_hkd": 58000, "price_usd": 7430, "condition": "mint", "deal_label": "fair_price", "deal_score": -2.5, "fair_market_value_hkd": 59500, "photo_idx": 7, "district": "Sheung Wan", "seller": "JLC Resale HK", "verified": True, "licensed": True, "box": True},
    # Vacheron Constantin
    {"id": 44, "source": "sothebys", "brand": "Vacheron Constantin", "model": "Overseas 4500V", "reference": "4500V/110A-B483", "price_hkd": 168000, "price_usd": 21530, "condition": "unworn", "deal_label": "fair_price", "deal_score": 0.0, "fair_market_value_hkd": 168000, "photo_idx": 1, "district": "Central", "seller": "Sotheby's", "verified": True, "licensed": True, "box": True},
    {"id": 45, "source": "christies", "brand": "Vacheron Constantin", "model": "Patrimony 40mm", "reference": "85180/000G-9230", "price_hkd": 145000, "price_usd": 18580, "condition": "excellent", "deal_label": "good_deal", "deal_score": -8.0, "fair_market_value_hkd": 158000, "photo_idx": 13, "district": "Central", "seller": "Christie's", "verified": True, "licensed": True, "box": True},
    # Grand Seiko
    {"id": 46, "source": "thehourglass", "brand": "Grand Seiko", "model": "Snowflake SBGA211", "reference": "SBGA211", "price_hkd": 38000, "price_usd": 4870, "condition": "mint", "deal_label": "good_deal", "deal_score": -10.0, "fair_market_value_hkd": 42200, "photo_idx": 4, "district": "Admiralty", "seller": "The Hour Glass", "verified": True, "licensed": True, "box": True},
    {"id": 47, "source": "carousell_hk", "brand": "Grand Seiko", "model": "Heritage 62GS", "reference": "SBGR257", "price_hkd": 28000, "price_usd": 3590, "condition": "excellent", "deal_label": "hot_deal", "deal_score": -14.0, "fair_market_value_hkd": 32600, "photo_idx": 12, "district": "TST", "seller": "GS Collector", "verified": True, "licensed": False, "box": True},
    # Zenith
    {"id": 48, "source": "chrono24", "brand": "Zenith", "model": "Chronomaster Sport", "reference": "03.3100.3600/69.M3100", "price_hkd": 68000, "price_usd": 8710, "condition": "unworn", "deal_label": "good_deal", "deal_score": -9.0, "fair_market_value_hkd": 74800, "photo_idx": 6, "district": "Central", "seller": "Zenith Boutique", "verified": True, "licensed": True, "box": True},
    {"id": 49, "source": "moonphasewatches", "brand": "Zenith", "model": "Defy Classic Titanium", "reference": "95.9000.670/51.M9000", "price_hkd": 42000, "price_usd": 5380, "condition": "excellent", "deal_label": "hot_deal", "deal_score": -16.0, "fair_market_value_hkd": 50000, "photo_idx": 0, "district": "Wan Chai", "seller": "Moon Phase Watches", "verified": True, "licensed": True, "box": True},
    # Hublot
    {"id": 50, "source": "wristcheck", "brand": "Hublot", "model": "Classic Fusion Titanium", "reference": "542.NX.1171.RX", "price_hkd": 52000, "price_usd": 6660, "condition": "mint", "deal_label": "fair_price", "deal_score": -3.0, "fair_market_value_hkd": 53600, "photo_idx": 8, "district": "Central", "seller": "WristCheck", "verified": True, "licensed": False, "box": True},
    # Blancpain
    {"id": 51, "source": "phillips", "brand": "Blancpain", "model": "Fifty Fathoms Bathyscaphe", "reference": "5000-1110-B52A", "price_hkd": 68000, "price_usd": 8710, "condition": "excellent", "deal_label": "good_deal", "deal_score": -10.0, "fair_market_value_hkd": 75600, "photo_idx": 14, "district": "Central", "seller": "Phillips", "verified": True, "licensed": True, "box": True},
]

DEALERS_DATA = [
    {"name": "WristCheck", "slug": "wristcheck", "dealer_type": "pre_owned", "website": "https://wristcheck.com", "district": "Central", "phone": "+852 2810 8888", "brands": ["Rolex", "Patek Philippe", "Audemars Piguet", "Cartier", "Jaeger-LeCoultre", "Hublot"], "rating": 4.8, "reviews": 124, "licensed": True, "verified": True},
    {"name": "The Hour Glass", "slug": "the-hour-glass", "dealer_type": "authorized_dealer", "website": "https://thehourglass.com", "district": "Admiralty", "phone": "+852 2523 3663", "brands": ["Rolex", "Omega", "IWC", "Panerai", "Grand Seiko", "TAG Heuer"], "rating": 4.7, "reviews": 89, "licensed": True, "verified": True},
    {"name": "Moon Phase Watches", "slug": "moon-phase-watches", "dealer_type": "pre_owned", "website": "https://moonphasewatches.hk", "district": "Central", "phone": "+852 2890 1122", "brands": ["Rolex", "Patek Philippe", "Omega", "Cartier", "Panerai", "Zenith", "Tudor"], "rating": 4.6, "reviews": 67, "licensed": True, "verified": True},
    {"name": "Watches of Switzerland", "slug": "watches-of-switzerland", "dealer_type": "authorized_dealer", "website": "https://watchesofswitzerland.hk", "district": "Central", "phone": "+852 2199 8188", "brands": ["Rolex", "Tudor", "TAG Heuer", "Breitling"], "rating": 4.5, "reviews": 45, "licensed": True, "verified": True},
    {"name": "European Watch Co.", "slug": "european-watch-co", "dealer_type": "grey_market", "website": "https://europeanwatch.com", "district": "Central", "phone": "+852 2526 7838", "brands": ["Rolex", "Patek Philippe", "IWC", "Omega"], "rating": 4.4, "reviews": 56, "licensed": True, "verified": True},
    {"name": "HK Luxury Time", "slug": "hk-luxury-time", "dealer_type": "pre_owned", "website": "", "district": "Central", "phone": "+852 9234 5678", "brands": ["Rolex", "Audemars Piguet"], "rating": 4.3, "reviews": 23, "licensed": True, "verified": False},
    {"name": "HK Watch Exchange", "slug": "hk-watch-exchange", "dealer_type": "pre_owned", "website": "", "district": "Wan Chai", "phone": "+852 9123 4567", "brands": ["Panerai", "Rolex", "Omega"], "rating": 4.2, "reviews": 18, "licensed": True, "verified": False},
]


def seed_database():
    """Seed database with demo data if empty."""
    db = SessionLocal()
    try:
        existing = db.query(WatchListing).first()
        if existing:
            print("Database already seeded, skipping.")
            return

        now = datetime.utcnow()

        for item in LISTINGS_DATA:
            listing = WatchListing(
                id=item["id"],
                source=item["source"],
                brand=item["brand"],
                model=item["model"],
                reference=item["reference"],
                price_hkd=item["price_hkd"],
                price_usd=item["price_usd"],
                condition=item["condition"],
                deal_label=item["deal_label"],
                deal_score=item["deal_score"],
                fair_market_value_hkd=item["fair_market_value_hkd"],
                photos=[PHOTOS[item["photo_idx"] % len(PHOTOS)]],
                location_district=item["district"],
                seller_name=item["seller"],
                seller_verified=item["verified"],
                licensed_second_hand_dealer=item["licensed"],
                box_papers=item["box"],
                listing_url=f"https://hkwatchhunter.com/listing/{item['id']}",
                scraped_at=now,
                is_active=True,
                payment_methods=["bank_transfer", "cash"],
                meets_in_person=True,
            )
            db.add(listing)

        for d in DEALERS_DATA:
            dealer = Dealer(
                name=d["name"],
                slug=d["slug"],
                dealer_type=d["dealer_type"],
                website=d["website"],
                district=d["district"],
                phone=d["phone"],
                brands_carried=d["brands"],
                rating=d["rating"],
                reviews_count=d["reviews"],
                licensed_second_hand_dealer=d["licensed"],
                verified=d["verified"],
            )
            db.add(dealer)

        db.commit()
        print(f"Seeded {len(LISTINGS_DATA)} listings and {len(DEALERS_DATA)} dealers.")
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    seed_database()

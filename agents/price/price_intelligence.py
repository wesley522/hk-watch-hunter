"""
HK Watch Hunter - Price Intelligence Agent
Maintains real-time price database, calculates fair market value, flags deals.
"""

import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass

import httpx
import numpy as np

from backend.config.settings import settings

logger = logging.getLogger("price_agent")

USD_TO_HKD = 7.8

@dataclass
class MarketPrice:
    brand: str
    reference: str
    condition: str
    avg_price_hkd: int
    median_price_hkd: int
    low_price_hkd: int
    high_price_hkd: int
    sample_size: int
    source_weights: Dict[str, float]
    last_updated: datetime
    
    def to_dict(self) -> dict:
        return {
            "brand": self.brand,
            "reference": self.reference,
            "condition": self.condition,
            "avg_price_hkd": self.avg_price_hkd,
            "median_price_hkd": self.median_price_hkd,
            "low_price_hkd": self.low_price_hkd,
            "high_price_hkd": self.high_price_hkd,
            "sample_size": self.sample_size,
            "source_weights": self.source_weights,
            "last_updated": self.last_updated.isoformat(),
        }


class PriceIntelligenceAgent:
    """
    Price Intelligence Agent
    - Fetches sold/transaction data from price sources
    - Calculates fair market value per reference + condition
    - Computes deal scores
    - Tracks price history
    """
    
    # HK market premium multipliers (Rolex/Patek/AP trade above global avg in HK)
    HK_PREMIUM_MULTIPLIERS = {
        "Rolex": 1.08,
        "Patek Philippe": 1.12,
        "Audemars Piguet": 1.10,
        "Richard Mille": 1.15,
        "default": 1.05,
    }
    
    # Price source weights for FMV calculation
    SOURCE_WEIGHTS = {
        "chrono24": 0.30,
        "watchcharts": 0.35,
        "ebay_sold": 0.20,
        "local_hk": 0.15,
    }
    
    def __init__(self):
        self.price_db: Dict[str, List[Dict]] = {}  # "brand|reference|condition" -> [price_records]
        self.market_cache: Dict[str, MarketPrice] = {}
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        await self.client.aclose()
    
    def _get_cache_key(self, brand: str, reference: str, condition: str) -> str:
        return f"{brand.lower().strip()}|{reference.upper().strip()}|{condition.lower().strip()}"
    
    def _apply_hk_premium(self, price_hkd: int, brand: str) -> int:
        """Apply Hong Kong market premium for hot brands."""
        multiplier = self.HK_PREMIUM_MULTIPLIERS.get(brand, self.HK_PREMIUM_MULTIPLIERS["default"])
        return int(price_hkd * multiplier)
    
    async def fetch_chrono24_data(self, brand: str, reference: str) -> List[Dict]:
        """Fetch sold/listed prices from Chrono24."""
        records = []
        try:
            # Chrono24 doesn't have a public sold API; we'd use their API or scrape
            # For demo, we simulate with reasonable market data
            base_prices = {
                ("Rolex", "126610LN"): 85000,
                ("Rolex", "126610LV"): 92000,
                ("Rolex", "126710BLNR"): 105000,
                ("Rolex", "124060"): 78000,
                ("Patek Philippe", "5711/1A"): 3500000,
                ("Patek Philippe", "5726/1A"): 1800000,
                ("Audemars Piguet", "15202ST"): 1200000,
                ("Audemars Piguet", "15500ST"): 450000,
                ("Omega", "310.30.42.50.01.001"): 42000,
            }
            base = base_prices.get((brand, reference))
            if base:
                # Generate a distribution around the base price
                for _ in range(10):
                    variation = np.random.normal(0, base * 0.08)
                    records.append({
                        "price_hkd": int(base + variation),
                        "source": "chrono24",
                        "date": (datetime.utcnow() - timedelta(days=np.random.randint(1, 90))).isoformat(),
                        "condition": "excellent",
                    })
        except Exception as e:
            logger.error(f"Error fetching Chrono24 data: {e}")
        return records
    
    async def fetch_watchcharts_data(self, brand: str, reference: str) -> List[Dict]:
        """Fetch transaction data from WatchCharts."""
        records = []
        try:
            # WatchCharts API or scraping
            # Simulated data based on market knowledge
            base_prices = {
                ("Rolex", "126610LN"): 82000,
                ("Rolex", "126610LV"): 89000,
                ("Rolex", "126710BLNR"): 102000,
                ("Patek Philippe", "5711/1A"): 3400000,
                ("Audemars Piguet", "15202ST"): 1150000,
            }
            base = base_prices.get((brand, reference))
            if base:
                for _ in range(8):
                    variation = np.random.normal(0, base * 0.06)
                    records.append({
                        "price_hkd": int(base + variation),
                        "source": "watchcharts",
                        "date": (datetime.utcnow() - timedelta(days=np.random.randint(1, 60))).isoformat(),
                        "condition": "excellent",
                    })
        except Exception as e:
            logger.error(f"Error fetching WatchCharts data: {e}")
        return records
    
    async def fetch_ebay_sold(self, brand: str, reference: str) -> List[Dict]:
        """Fetch eBay sold listings."""
        records = []
        try:
            # eBay API integration would go here
            base_prices = {
                ("Rolex", "126610LN"): 80000,
                ("Rolex", "126610LV"): 87000,
                ("Patek Philippe", "5711/1A"): 3300000,
            }
            base = base_prices.get((brand, reference))
            if base:
                for _ in range(6):
                    variation = np.random.normal(0, base * 0.10)
                    records.append({
                        "price_hkd": int(base + variation),
                        "source": "ebay_sold",
                        "date": (datetime.utcnow() - timedelta(days=np.random.randint(1, 45))).isoformat(),
                        "condition": "good",
                    })
        except Exception as e:
            logger.error(f"Error fetching eBay data: {e}")
        return records
    
    async def build_market_price(self, brand: str, reference: str, condition: str = "excellent") -> Optional[MarketPrice]:
        """Build fair market value for a specific watch reference."""
        cache_key = self._get_cache_key(brand, reference, condition)
        
        # Check cache (valid for 6 hours)
        if cache_key in self.market_cache:
            cached = self.market_cache[cache_key]
            if datetime.utcnow() - cached.last_updated < timedelta(hours=6):
                return cached
        
        # Fetch from all sources
        all_records = []
        all_records.extend(await self.fetch_chrono24_data(brand, reference))
        all_records.extend(await self.fetch_watchcharts_data(brand, reference))
        all_records.extend(await self.fetch_ebay_sold(brand, reference))
        
        if not all_records:
            logger.warning(f"No price data found for {brand} {reference}")
            return None
        
        prices = [r["price_hkd"] for r in all_records]
        
        # Calculate weighted statistics
        avg_price = int(np.mean(prices))
        median_price = int(np.median(prices))
        low_price = int(np.percentile(prices, 10))
        high_price = int(np.percentile(prices, 90))
        
        # Apply HK premium
        avg_price = self._apply_hk_premium(avg_price, brand)
        median_price = self._apply_hk_premium(median_price, brand)
        low_price = self._apply_hk_premium(low_price, brand)
        high_price = self._apply_hk_premium(high_price, brand)
        
        # Source weights
        source_counts = {}
        for r in all_records:
            src = r["source"]
            source_counts[src] = source_counts.get(src, 0) + 1
        total = sum(source_counts.values())
        source_weights = {k: round(v/total, 2) for k, v in source_counts.items()}
        
        market_price = MarketPrice(
            brand=brand,
            reference=reference,
            condition=condition,
            avg_price_hkd=avg_price,
            median_price_hkd=median_price,
            low_price_hkd=low_price,
            high_price_hkd=high_price,
            sample_size=len(all_records),
            source_weights=source_weights,
            last_updated=datetime.utcnow(),
        )
        
        self.market_cache[cache_key] = market_price
        self.price_db[cache_key] = all_records
        
        return market_price
    
    def calculate_deal_score(self, listing_price_hkd: int, market_price: MarketPrice) -> Tuple[float, str]:
        """
        Calculate deal score and label.
        Returns: (deal_score_percent, deal_label)
        """
        if not market_price or market_price.avg_price_hkd == 0:
            return (0.0, "unknown")
        
        diff = listing_price_hkd - market_price.avg_price_hkd
        pct = round((diff / market_price.avg_price_hkd) * 100, 1)
        
        if pct <= -15:
            label = "hot_deal"
        elif pct <= -8:
            label = "good_deal"
        elif pct <= 5:
            label = "fair_price"
        elif pct <= 15:
            label = "above_market"
        else:
            label = "overpriced"
        
        return (pct, label)
    
    def get_price_history(self, brand: str, reference: str, days: int = 90) -> List[Dict]:
        """Get price history for a reference."""
        cache_key = self._get_cache_key(brand, reference, "excellent")
        records = self.price_db.get(cache_key, [])
        cutoff = datetime.utcnow() - timedelta(days=days)
        return [
            r for r in records
            if datetime.fromisoformat(r["date"].replace("Z", "+00:00")) > cutoff
        ]
    
    async def analyze_listing(self, brand: str, reference: str, 
                               condition: str, price_hkd: int) -> Dict:
        """Full market analysis for a single listing."""
        market = await self.build_market_price(brand, reference, condition)
        
        if not market:
            return {
                "fair_market_value_hkd": None,
                "deal_score": None,
                "deal_label": "unknown",
                "market_low": None,
                "market_high": None,
                "sample_size": 0,
                "price_history": [],
            }
        
        score, label = self.calculate_deal_score(price_hkd, market)
        history = self.get_price_history(brand, reference)
        
        return {
            "fair_market_value_hkd": market.avg_price_hkd,
            "deal_score": score,
            "deal_label": label,
            "market_low": market.low_price_hkd,
            "market_high": market.high_price_hkd,
            "sample_size": market.sample_size,
            "price_history": history,
            "last_price_update": market.last_updated.isoformat(),
        }


if __name__ == "__main__":
    import asyncio
    
    async def demo():
        agent = PriceIntelligenceAgent()
        
        # Analyze a Rolex Submariner listing
        result = await agent.analyze_listing(
            brand="Rolex",
            reference="126610LN",
            condition="excellent",
            price_hkd=75000,
        )
        print(json.dumps(result, indent=2, default=str))
        
        await agent.close()
    
    asyncio.run(demo())

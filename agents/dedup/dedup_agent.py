"""
HK Watch Hunter - Data Quality & Deduplication Agent
Cleans, deduplicates, and merges overlapping listings.
"""

import logging
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set, Tuple
from dataclasses import dataclass, asdict
from difflib import SequenceMatcher

from backend.config.settings import settings

logger = logging.getLogger("dedup_agent")

@dataclass
class DeduplicationResult:
    canonical_id: Optional[str]
    is_duplicate: bool
    confidence: float
    matched_fields: List[str]
    action: str  # "keep", "merge", "archive"


class DedupAgent:
    """
    Data Quality & Deduplication Agent
    - Fuzzy matching on brand + reference + price + condition
    - Photo hash comparison
    - Seller cross-reference
    - Stale listing detection
    """
    
    # Fuzzy match thresholds
    REF_MATCH_THRESHOLD = 0.95  # Exact reference match
    PRICE_THRESHOLD_PCT = 0.15  # Within 15% price
    TITLE_SIM_THRESHOLD = 0.75
    
    # Stale listing rules
    STALE_DAYS = 30
    
    def __init__(self):
        self.seen_fingerprints: Set[str] = set()
        self.canonical_index: Dict[str, dict] = {}  # fingerprint -> canonical listing
    
    def _normalize_reference(self, ref: Optional[str]) -> str:
        if not ref:
            return ""
        return ref.upper().strip().replace("-", "").replace(" ", "")
    
    def _normalize_brand(self, brand: str) -> str:
        aliases = {
            "ap": "audemars piguet",
            "audemars": "audemars piguet",
            "pp": "patek philippe",
            "patek": "patek philippe",
            "jlc": "jaeger-lecoultre",
            "vc": "vacheron constantin",
            "als": "a. lange & söhne",
            "rm": "richard mille",
        }
        b = brand.lower().strip()
        return aliases.get(b, b)
    
    def _compute_fingerprint(self, listing: dict) -> str:
        """Generate dedup fingerprint from key fields."""
        brand = self._normalize_brand(listing.get("brand", ""))
        ref = self._normalize_reference(listing.get("reference", ""))
        price = str(listing.get("price_hkd", 0) // 1000)  # Round to nearest 1K
        condition = (listing.get("condition") or "").lower()
        
        key = f"{brand}|{ref}|{price}k|{condition}"
        return hashlib.sha256(key.encode()).hexdigest()[:16]
    
    def _compute_photo_hash(self, photos: List[str]) -> Optional[str]:
        """Simple hash of photo URLs for comparison."""
        if not photos:
            return None
        sorted_urls = sorted(photos)
        return hashlib.sha256("|".join(sorted_urls).encode()).hexdigest()[:12]
    
    def _title_similarity(self, a: str, b: str) -> float:
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()
    
    def _price_similarity(self, p1: Optional[int], p2: Optional[int]) -> float:
        if not p1 or not p2 or p1 == 0:
            return 0.0
        diff = abs(p1 - p2) / max(p1, p2)
        return 1.0 - min(diff, 1.0)
    
    def find_duplicate(self, listing: dict, existing_listings: List[dict]) -> Optional[Tuple[dict, float]]:
        """
        Find if a listing is a duplicate of an existing one.
        Returns (matched_listing, confidence) or None.
        """
        best_match = None
        best_confidence = 0.0
        
        fp = self._compute_fingerprint(listing)
        photo_hash = self._compute_photo_hash(listing.get("photos", []))
        
        for existing in existing_listings:
            # Quick reject: different brand
            if self._normalize_brand(existing.get("brand", "")) != self._normalize_brand(listing.get("brand", "")):
                continue
            
            # Quick reject: different reference
            if self._normalize_reference(existing.get("reference")) != self._normalize_reference(listing.get("reference")):
                continue
            
            confidence = 0.0
            matched_fields = []
            
            # Exact fingerprint match = high confidence
            existing_fp = self._compute_fingerprint(existing)
            if fp == existing_fp:
                confidence += 0.5
                matched_fields.append("fingerprint")
            
            # Photo hash match
            existing_photo_hash = self._compute_photo_hash(existing.get("photos", []))
            if photo_hash and existing_photo_hash and photo_hash == existing_photo_hash:
                confidence += 0.3
                matched_fields.append("photos")
            
            # Price similarity
            price_sim = self._price_similarity(
                listing.get("price_hkd"), existing.get("price_hkd")
            )
            if price_sim > 0.85:
                confidence += 0.15
                matched_fields.append("price")
            
            # Title similarity
            title_sim = self._title_similarity(
                listing.get("model") or listing.get("description") or "",
                existing.get("model") or existing.get("description") or ""
            )
            if title_sim > self.TITLE_SIM_THRESHOLD:
                confidence += 0.1
                matched_fields.append("title")
            
            # Same seller = bonus
            if listing.get("seller_name") and existing.get("seller_name"):
                if listing["seller_name"].lower() == existing["seller_name"].lower():
                    confidence += 0.2
                    matched_fields.append("seller")
            
            if confidence > best_confidence and confidence >= 0.5:
                best_confidence = confidence
                best_match = existing
        
        if best_match:
            return (best_match, best_confidence)
        return None
    
    def merge_listings(self, new_listing: dict, existing: dict) -> dict:
        """Merge two duplicate listings, keeping best data from each."""
        merged = dict(existing)
        
        # Keep best photos (more photos wins)
        new_photos = new_listing.get("photos", [])
        old_photos = existing.get("photos", [])
        if len(new_photos) > len(old_photos):
            merged["photos"] = new_photos
        
        # Keep lower price if from reliable source
        new_price = new_listing.get("price_hkd")
        old_price = existing.get("price_hkd")
        if new_price and old_price and new_price < old_price:
            reliable_sources = {"wristcheck", "chrono24", "watchfinder", "davidsw"}
            if new_listing.get("source") in reliable_sources:
                merged["price_hkd"] = new_price
                merged["price_usd"] = new_listing.get("price_usd")
        
        # Keep better description (longer = more detail)
        new_desc = new_listing.get("description") or ""
        old_desc = existing.get("description") or ""
        if len(new_desc) > len(old_desc):
            merged["description"] = new_desc
        
        # Merge payment methods
        new_pm = set(new_listing.get("payment_methods", []))
        old_pm = set(existing.get("payment_methods", []))
        merged["payment_methods"] = sorted(list(new_pm | old_pm))
        
        # Track duplicate sources
        dup_sources = set(existing.get("duplicate_sources", []))
        dup_sources.add(new_listing.get("source"))
        dup_sources.add(existing.get("source"))
        merged["duplicate_sources"] = sorted(list(dup_sources))
        
        # Update timestamp
        merged["last_updated"] = datetime.utcnow().isoformat()
        
        return merged
    
    def is_stale(self, listing: dict) -> bool:
        """Check if a listing is stale (>30 days old)."""
        scraped_str = listing.get("scraped_at") or listing.get("last_updated")
        if not scraped_str:
            return True
        try:
            scraped = datetime.fromisoformat(scraped_str.replace("Z", "+00:00").replace("+00:00", ""))
            return datetime.utcnow() - scraped > timedelta(days=self.STALE_DAYS)
        except:
            return True
    
    def process_batch(self, new_listings: List[dict], existing_listings: List[dict]) -> Dict:
        """
        Process a batch of new listings against existing database.
        Returns dict with actions taken.
        """
        results = {
            "inserted": [],
            "merged": [],
            "archived": [],
            "stale_detected": [],
        }
        
        # First, check existing for stale listings
        for existing in existing_listings:
            if self.is_stale(existing):
                results["stale_detected"].append(existing.get("id"))
        
        # Process new listings
        for listing in new_listings:
            dup_result = self.find_duplicate(listing, existing_listings)
            
            if dup_result:
                matched, confidence = dup_result
                logger.info(f"Duplicate found: {listing.get('brand')} {listing.get('reference')} "
                           f"(confidence: {confidence:.2f})")
                
                merged = self.merge_listings(listing, matched)
                results["merged"].append({
                    "new_listing": listing,
                    "matched_id": matched.get("id"),
                    "confidence": confidence,
                    "merged": merged,
                })
            else:
                # New unique listing
                listing["is_canonical"] = True
                listing["duplicate_sources"] = []
                results["inserted"].append(listing)
        
        return results
    
    def validate_seller(self, listing: dict, dealer_db: List[dict]) -> dict:
        """Cross-reference seller against dealer database."""
        seller_name = (listing.get("seller_name") or "").lower().strip()
        
        for dealer in dealer_db:
            dealer_name = dealer.get("name", "").lower().strip()
            if seller_name == dealer_name or seller_name in dealer_name or dealer_name in seller_name:
                return {
                    "verified": dealer.get("verified", False),
                    "licensed": dealer.get("licensed_second_hand_dealer", False),
                    "rating": dealer.get("rating"),
                    "reviews": dealer.get("reviews_count", 0),
                    "dealer_id": dealer.get("id"),
                }
        
        return {
            "verified": False,
            "licensed": False,
            "rating": None,
            "reviews": 0,
            "dealer_id": None,
        }


if __name__ == "__main__":
    agent = DedupAgent()
    
    # Demo data
    existing = [
        {
            "id": "1",
            "source": "chrono24",
            "brand": "Rolex",
            "reference": "126610LN",
            "price_hkd": 85000,
            "condition": "unworn",
            "photos": ["https://img1.com/a.jpg"],
            "seller_name": "HK Luxury Watches",
            "model": "Rolex Submariner Date 126610LN",
        }
    ]
    
    new_listings = [
        {
            "source": "carousell_hk",
            "brand": "Rolex",
            "reference": "126610LN",
            "price_hkd": 82000,
            "condition": "unworn",
            "photos": ["https://img1.com/a.jpg"],
            "seller_name": "HK Luxury Watches",
            "model": "Rolex Submariner 126610LN Black",
        },
        {
            "source": "wristcheck",
            "brand": "Patek Philippe",
            "reference": "5711/1A",
            "price_hkd": 3500000,
            "condition": "excellent",
            "photos": ["https://img2.com/b.jpg"],
            "seller_name": "WristCheck",
            "model": "Patek Philippe Nautilus 5711",
        }
    ]
    
    results = agent.process_batch(new_listings, existing)
    import json
    print(json.dumps(results, indent=2, default=str))

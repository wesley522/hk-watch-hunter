"""
HK Watch Hunter - Notification / Alert Agent
Real-time alerts for price drops, new listings, rare pieces.
"""

import logging
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set
from dataclasses import dataclass
from enum import Enum

from backend.config.settings import settings

logger = logging.getLogger("alert_agent")

class AlertType(str, Enum):
    NEW_LISTING = "new_listing"
    PRICE_DROP = "price_drop"
    BELOW_MARKET = "below_market"
    RARE_PIECE = "rare_piece"
    BACK_IN_STOCK = "back_in_stock"
    SELLER_VERIFIED = "seller_verified"

class AlertChannel(str, Enum):
    PUSH = "push"
    EMAIL = "email"
    WHATSAPP = "whatsapp"
    WEBHOOK = "webhook"

@dataclass
class AlertTrigger:
    alert_type: AlertType
    user_id: int
    listing_id: int
    title: str
    message: str
    old_price: Optional[int]
    new_price: Optional[int]
    market_discount_pct: Optional[float]
    channels: List[AlertChannel]
    created_at: datetime


class AlertAgent:
    """
    Notification / Alert Agent
    - Monitors listings for trigger conditions
    - Sends alerts via push, email, WhatsApp
    - Manages user preferences and thresholds
    """
    
    # Thresholds
    PRICE_DROP_THRESHOLD_PCT = 5.0  # Alert if price drops 5%+
    BELOW_MARKET_THRESHOLD_PCT = 10.0  # Alert if 10%+ below market
    RARE_PIECE_BRANDS = {"Patek Philippe", "Audemars Piguet", "Richard Mille", 
                         "A. Lange & Söhne", "Vacheron Constantin", "F.P. Journe"}
    RARE_PIECE_REFERENCES = {
        "5711/1A", "5726/1A", "15202ST", "15500ST", "26240ST",
        "126710BLRO", "126720VTNR", "116500LN", "116506",
    }
    
    def __init__(self):
        self.sent_alerts: Set[str] = set()  # Prevent duplicate alerts
        self.user_preferences: Dict[int, dict] = {}
    
    def _generate_alert_id(self, trigger: AlertTrigger) -> str:
        """Unique ID for deduplication."""
        key = f"{trigger.user_id}|{trigger.listing_id}|{trigger.alert_type.value}|{trigger.created_at.strftime('%Y%m%d')}"
        return hash(key)  # Simple hash for demo
    
    def check_new_listing(self, listing: dict, user_searches: List[dict]) -> List[AlertTrigger]:
        """Check if new listing matches any saved user search."""
        triggers = []
        
        for search in user_searches:
            filters = search.get("filters", {})
            
            # Brand match
            if filters.get("brand") and listing.get("brand"):
                if filters["brand"].lower() != listing["brand"].lower():
                    continue
            
            # Reference match
            if filters.get("reference") and listing.get("reference"):
                if filters["reference"].upper() != listing["reference"].upper():
                    continue
            
            # Price range
            price = listing.get("price_hkd")
            if price:
                if filters.get("max_price_hkd") and price > filters["max_price_hkd"]:
                    continue
                if filters.get("min_price_hkd") and price < filters["min_price_hkd"]:
                    continue
            
            # Condition filter
            if filters.get("condition") and listing.get("condition"):
                if filters["condition"].lower() != listing["condition"].lower():
                    continue
            
            # All filters matched
            triggers.append(AlertTrigger(
                alert_type=AlertType.NEW_LISTING,
                user_id=search["user_id"],
                listing_id=listing.get("id", 0),
                title=f"New {listing.get('brand', 'Watch')} Listing!",
                message=f"A {listing.get('brand')} {listing.get('model', '')} "
                        f"has been listed for HKD {listing.get('price_hkd', 'N/A'):,} "
                        f"on {listing.get('source', 'Unknown')}.",
                old_price=None,
                new_price=listing.get("price_hkd"),
                market_discount_pct=listing.get("deal_score"),
                channels=[AlertChannel.PUSH, AlertChannel.EMAIL],
                created_at=datetime.utcnow(),
            ))
        
        return triggers
    
    def check_price_drop(self, listing: dict, previous_price: int) -> Optional[AlertTrigger]:
        """Check if listing price dropped significantly."""
        current_price = listing.get("price_hkd")
        if not current_price or not previous_price or previous_price == 0:
            return None
        
        drop_pct = ((previous_price - current_price) / previous_price) * 100
        
        if drop_pct >= self.PRICE_DROP_THRESHOLD_PCT:
            return AlertTrigger(
                alert_type=AlertType.PRICE_DROP,
                user_id=0,  # Would be populated from watchlist
                listing_id=listing.get("id", 0),
                title=f"Price Drop: {listing.get('brand', 'Watch')}",
                message=f"Price dropped {drop_pct:.1f}%! "
                        f"Was HKD {previous_price:,}, now HKD {current_price:,}.",
                old_price=previous_price,
                new_price=current_price,
                market_discount_pct=listing.get("deal_score"),
                channels=[AlertChannel.PUSH, AlertChannel.EMAIL],
                created_at=datetime.utcnow(),
            )
        return None
    
    def check_below_market(self, listing: dict) -> Optional[AlertTrigger]:
        """Check if listing is significantly below market value."""
        deal_score = listing.get("deal_score")
        if deal_score is None:
            return None
        
        if abs(deal_score) >= self.BELOW_MARKET_THRESHOLD_PCT and deal_score < 0:
            return AlertTrigger(
                alert_type=AlertType.BELOW_MARKET,
                user_id=0,
                listing_id=listing.get("id", 0),
                title=f"Deal Alert: {listing.get('brand', 'Watch')}",
                message=f"This {listing.get('brand')} is {abs(deal_score):.1f}% below market value! "
                        f"Listed at HKD {listing.get('price_hkd', 0):,}",
                old_price=None,
                new_price=listing.get("price_hkd"),
                market_discount_pct=deal_score,
                channels=[AlertChannel.PUSH, AlertChannel.EMAIL, AlertChannel.WHATSAPP],
                created_at=datetime.utcnow(),
            )
        return None
    
    def check_rare_piece(self, listing: dict) -> Optional[AlertTrigger]:
        """Check if listing is a rare or discontinued piece."""
        brand = listing.get("brand", "")
        reference = listing.get("reference", "")
        is_limited = listing.get("limited_edition", False)
        is_discontinued = listing.get("discontinued", False)
        
        is_rare_brand = brand in self.RARE_PIECE_BRANDS
        is_rare_ref = reference in self.RARE_PIECE_REFERENCES
        
        if is_rare_brand or is_rare_ref or is_limited or is_discontinued:
            rarity_reasons = []
            if is_rare_brand:
                rarity_reasons.append(f"{brand} (prestige brand)")
            if is_rare_ref:
                rarity_reasons.append(f"Reference {reference} (high demand)")
            if is_limited:
                rarity_reasons.append("Limited Edition")
            if is_discontinued:
                rarity_reasons.append("Discontinued Model")
            
            return AlertTrigger(
                alert_type=AlertType.RARE_PIECE,
                user_id=0,
                listing_id=listing.get("id", 0),
                title=f"Rare Piece Alert: {brand} {reference}",
                message=f"A rare {brand} {reference} has appeared! "
                        f"Reasons: {', '.join(rarity_reasons)}. "
                        f"Price: HKD {listing.get('price_hkd', 0):,}",
                old_price=None,
                new_price=listing.get("price_hkd"),
                market_discount_pct=listing.get("deal_score"),
                channels=[AlertChannel.PUSH, AlertChannel.EMAIL, AlertChannel.WHATSAPP],
                created_at=datetime.utcnow(),
            )
        return None
    
    def process_listing(self, listing: dict, 
                        user_searches: List[dict],
                        previous_price: Optional[int] = None) -> List[AlertTrigger]:
        """Run all alert checks on a listing."""
        triggers = []
        
        # New listing matches
        triggers.extend(self.check_new_listing(listing, user_searches))
        
        # Price drop
        if previous_price:
            drop_trigger = self.check_price_drop(listing, previous_price)
            if drop_trigger:
                triggers.append(drop_trigger)
        
        # Below market
        below_trigger = self.check_below_market(listing)
        if below_trigger:
            triggers.append(below_trigger)
        
        # Rare piece
        rare_trigger = self.check_rare_piece(listing)
        if rare_trigger:
            triggers.append(rare_trigger)
        
        # Deduplicate
        unique_triggers = []
        for t in triggers:
            alert_id = self._generate_alert_id(t)
            if alert_id not in self.sent_alerts:
                self.sent_alerts.add(alert_id)
                unique_triggers.append(t)
        
        return unique_triggers
    
    async def send_alert(self, trigger: AlertTrigger) -> bool:
        """Send alert through configured channels."""
        success = True
        
        for channel in trigger.channels:
            try:
                if channel == AlertChannel.PUSH:
                    await self._send_push(trigger)
                elif channel == AlertChannel.EMAIL:
                    await self._send_email(trigger)
                elif channel == AlertChannel.WHATSAPP:
                    await self._send_whatsapp(trigger)
                elif channel == AlertChannel.WEBHOOK:
                    await self._send_webhook(trigger)
            except Exception as e:
                logger.error(f"Failed to send {channel.value} alert: {e}")
                success = False
        
        return success
    
    async def _send_push(self, trigger: AlertTrigger):
        """Send Firebase Cloud Messaging push notification."""
        # Production: Integrate firebase_admin.messaging
        logger.info(f"[PUSH] To user {trigger.user_id}: {trigger.title}")
    
    async def _send_email(self, trigger: AlertTrigger):
        """Send email notification."""
        # Production: Integrate SendGrid/AWS SES
        logger.info(f"[EMAIL] To user {trigger.user_id}: {trigger.title}")
    
    async def _send_whatsapp(self, trigger: AlertTrigger):
        """Send WhatsApp Business API message."""
        # Production: Integrate WhatsApp Business API
        logger.info(f"[WHATSAPP] To user {trigger.user_id}: {trigger.title}")
    
    async def _send_webhook(self, trigger: AlertTrigger):
        """Send webhook to external system."""
        # Production: POST to configured webhook URL
        logger.info(f"[WEBHOOK] For user {trigger.user_id}: {trigger.title}")
    
    def get_alert_stats(self) -> Dict:
        """Get alert system statistics."""
        return {
            "total_sent_alerts": len(self.sent_alerts),
            "alert_types": {t.value: 0 for t in AlertType},
            "last_checked": datetime.utcnow().isoformat(),
        }


if __name__ == "__main__":
    import asyncio
    
    async def demo():
        agent = AlertAgent()
        
        # Demo listing
        listing = {
            "id": 123,
            "brand": "Rolex",
            "model": "Submariner Date",
            "reference": "126610LN",
            "price_hkd": 75000,
            "deal_score": -12.5,
            "source": "chrono24",
            "condition": "excellent",
            "limited_edition": False,
            "discontinued": False,
        }
        
        user_searches = [
            {"user_id": 1, "filters": {"brand": "Rolex", "max_price_hkd": 100000}},
            {"user_id": 2, "filters": {"reference": "126610LN"}},
        ]
        
        triggers = agent.process_listing(listing, user_searches, previous_price=82000)
        
        for t in triggers:
            print(f"\nAlert: {t.alert_type.value}")
            print(f"Title: {t.title}")
            print(f"Message: {t.message}")
            await agent.send_alert(t)
    
    asyncio.run(demo())

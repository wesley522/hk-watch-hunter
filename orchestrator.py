"""
HK Watch Hunter - Main Orchestrator
Coordinates all agents in the swarm.
"""

import asyncio
import logging
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional

from sqlalchemy.orm import Session

from backend.config.settings import settings
from backend.models.database import init_db, get_db, WatchListing, PriceRecord, Dealer
from agents.crawler.scraper import CrawlerOrchestrator
from agents.crawler.sources import get_active_sources
from agents.price.price_intelligence import PriceIntelligenceAgent
from agents.dedup.dedup_agent import DedupAgent
from agents.image.image_agent import ImageVerificationAgent
from agents.alerts.alert_agent import AlertAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("orchestrator")


class HKWatchHunterOrchestrator:
    """
    Central orchestrator for the HK Watch Hunter agent swarm.
    
    Execution Order:
    1. Crawler Agent -> scrape all sources
    2. Image Agent -> process photos in parallel
    3. Price Agent -> build baseline market data
    4. Dedup Agent -> deduplicate and merge
    5. Alert Agent -> check triggers
    """
    
    def __init__(self):
        self.crawler = CrawlerOrchestrator()
        self.price_agent = PriceIntelligenceAgent()
        self.dedup_agent = DedupAgent()
        self.image_agent = ImageVerificationAgent()
        self.alert_agent = AlertAgent()
        
        self.stats = {
            "total_scraped": 0,
            "total_inserted": 0,
            "total_merged": 0,
            "total_stale": 0,
            "alerts_triggered": 0,
            "last_run": None,
        }
    
    async def close(self):
        await self.price_agent.close()
        await self.image_agent.close()
    
    async def run_crawl_cycle(self, source_ids: Optional[List[str]] = None) -> Dict:
        """
        Run a full crawl cycle.
        """
        logger.info("=" * 60)
        logger.info("🕵️  Starting HK Watch Hunter Crawl Cycle")
        logger.info("=" * 60)
        
        cycle_start = datetime.utcnow()
        
        # Step 1: CRAWL
        logger.info("📡 Step 1/5: Crawling sources...")
        scraped_watches = await self.crawler.run_all(source_ids=source_ids)
        self.stats["total_scraped"] += len(scraped_watches)
        logger.info(f"✅ Scraped {len(scraped_watches)} watches")
        
        # Step 2: IMAGE ANALYSIS (parallel with price analysis)
        logger.info("📸 Step 2/5: Analyzing photos...")
        photo_tasks = []
        for watch in scraped_watches:
            if watch.photos:
                photo_tasks.append(self.image_agent.analyze_listing_photos(watch.photos))
        
        photo_results = await asyncio.gather(*photo_tasks, return_exceptions=True) if photo_tasks else []
        logger.info(f"✅ Analyzed photos for {len(photo_results)} listings")
        
        # Step 3: PRICE INTELLIGENCE
        logger.info("💰 Step 3/5: Building market prices...")
        price_tasks = []
        for watch in scraped_watches:
            if watch.reference and watch.price_hkd:
                price_tasks.append(
                    self.price_agent.analyze_listing(
                        brand=watch.brand,
                        reference=watch.reference,
                        condition=watch.condition or "excellent",
                        price_hkd=watch.price_hkd,
                    )
                )
        
        price_results = await asyncio.gather(*price_tasks, return_exceptions=True) if price_tasks else []
        logger.info(f"✅ Analyzed pricing for {len(price_results)} listings")
        
        # Step 4: DEDUPLICATION & DATABASE INSERT
        logger.info("🧹 Step 4/5: Deduplicating and saving...")
        
        # Get existing listings for dedup
        db_gen = get_db()
        db = next(db_gen)
        
        try:
            # Fetch recent active listings for comparison
            recent_cutoff = datetime.utcnow() - timedelta(days=7)
            existing = db.query(WatchListing).filter(
                WatchListing.is_active == True,
                WatchListing.scraped_at >= recent_cutoff,
            ).all()
            
            existing_dicts = [self._listing_to_dict(e) for e in existing]
            
            # Convert scraped watches to dicts
            new_dicts = []
            for i, watch in enumerate(scraped_watches):
                w_dict = {
                    "source": watch.source,
                    "brand": watch.brand,
                    "model": watch.model,
                    "reference": watch.reference,
                    "price_hkd": watch.price_hkd,
                    "price_usd": watch.price_usd,
                    "condition": watch.condition,
                    "box_papers": watch.box_papers,
                    "location": watch.location,
                    "seller_type": watch.seller_type,
                    "seller_name": watch.seller_name,
                    "seller_verified": watch.seller_verified,
                    "photos": watch.photos,
                    "listing_url": watch.listing_url,
                    "external_id": watch.external_id,
                    "description": watch.description,
                    "year": watch.year,
                    "material": watch.material,
                    "diameter_mm": watch.diameter_mm,
                    "dial_color": watch.dial_color,
                    "movement": watch.movement,
                    "bracelet": watch.bracelet,
                    "limited_edition": watch.limited_edition,
                    "payment_methods": watch.payment_methods,
                    "district": watch.district,
                    "meets_in_person": watch.meets_in_person,
                    "scraped_at": watch.scraped_at,
                    "raw_data": watch.raw_data,
                }
                
                # Attach photo analysis
                if i < len(photo_results) and not isinstance(photo_results[i], Exception):
                    w_dict["photo_quality_score"] = photo_results[i].get("avg_quality_score")
                    w_dict["uses_stock_photos"] = photo_results[i].get("has_stock_photos")
                    w_dict["fake_risk_score"] = photo_results[i].get("avg_fake_risk")
                
                # Attach price analysis
                if i < len(price_results) and not isinstance(price_results[i], Exception):
                    pa = price_results[i]
                    w_dict["fair_market_value_hkd"] = pa.get("fair_market_value_hkd")
                    w_dict["deal_score"] = pa.get("deal_score")
                    w_dict["deal_label"] = pa.get("deal_label")
                    w_dict["price_history"] = pa.get("price_history", [])
                
                new_dicts.append(w_dict)
            
            # Deduplicate
            dedup_result = self.dedup_agent.process_batch(new_dicts, existing_dicts)
            
            # Insert new listings
            for new_listing in dedup_result["inserted"]:
                db_listing = WatchListing(**new_listing)
                db.add(db_listing)
            
            # Merge duplicates
            for merge_info in dedup_result["merged"]:
                merged_data = merge_info["merged"]
                # Find existing and update
                existing_listing = db.query(WatchListing).filter(
                    WatchListing.id == merge_info["matched_id"]
                ).first()
                if existing_listing:
                    for key, value in merged_data.items():
                        if hasattr(existing_listing, key):
                            setattr(existing_listing, key, value)
            
            # Mark stale listings
            stale_ids = dedup_result["stale_detected"]
            if stale_ids:
                db.query(WatchListing).filter(
                    WatchListing.id.in_(stale_ids)
                ).update({"is_stale": True, "is_active": False}, synchronize_session=False)
            
            db.commit()
            
            self.stats["total_inserted"] += len(dedup_result["inserted"])
            self.stats["total_merged"] += len(dedup_result["merged"])
            self.stats["total_stale"] += len(stale_ids)
            
            logger.info(f"✅ Inserted: {len(dedup_result['inserted'])}, "
                       f"Merged: {len(dedup_result['merged'])}, "
                       f"Stale: {len(stale_ids)}")
            
            # Step 5: ALERTS
            logger.info("🔔 Step 5/5: Checking alert triggers...")
            
            # Get all active listings for alert processing
            active_listings = db.query(WatchListing).filter(
                WatchListing.is_active == True,
                WatchListing.scraped_at >= cycle_start,
            ).all()
            
            # Get user saved searches (placeholder)
            user_searches = []  # Would fetch from DB
            
            total_alerts = 0
            for listing in active_listings:
                listing_dict = self._listing_to_dict(listing)
                triggers = self.alert_agent.process_listing(listing_dict, user_searches)
                total_alerts += len(triggers)
                
                for trigger in triggers:
                    await self.alert_agent.send_alert(trigger)
            
            self.stats["alerts_triggered"] += total_alerts
            logger.info(f"✅ Triggered {total_alerts} alerts")
            
        finally:
            db.close()
        
        cycle_end = datetime.utcnow()
        self.stats["last_run"] = cycle_end.isoformat()
        duration = (cycle_end - cycle_start).total_seconds()
        
        logger.info("=" * 60)
        logger.info(f"🏁 Cycle complete in {duration:.1f}s")
        logger.info(f"   Scraped: {len(scraped_watches)}")
        logger.info(f"   Inserted: {len(dedup_result.get('inserted', []))}")
        logger.info(f"   Merged: {len(dedup_result.get('merged', []))}")
        logger.info(f"   Alerts: {total_alerts}")
        logger.info("=" * 60)
        
        return {
            "cycle_start": cycle_start.isoformat(),
            "cycle_end": cycle_end.isoformat(),
            "duration_seconds": duration,
            "scraped": len(scraped_watches),
            "inserted": len(dedup_result.get("inserted", [])),
            "merged": len(dedup_result.get("merged", [])),
            "stale_removed": len(dedup_result.get("stale_detected", [])),
            "alerts_triggered": total_alerts,
        }
    
    def _listing_to_dict(self, listing: WatchListing) -> dict:
        """Convert DB listing to dict for dedup agent."""
        return {
            "id": listing.id,
            "source": listing.source,
            "brand": listing.brand,
            "model": listing.model,
            "reference": listing.reference,
            "price_hkd": listing.price_hkd,
            "condition": listing.condition,
            "photos": listing.photos or [],
            "seller_name": listing.seller_name,
            "description": listing.description,
            "scraped_at": listing.scraped_at.isoformat() if listing.scraped_at else None,
            "listing_url": listing.listing_url,
            "payment_methods": listing.payment_methods or [],
            "is_active": listing.is_active,
            "raw_data": listing.raw_data or {},
        }
    
    def get_stats(self) -> dict:
        return {
            **self.stats,
            "active_sources": len(get_active_sources()),
            "agents": ["crawler", "image", "price", "dedup", "alerts"],
        }
    
    async def run_continuous(self, interval_minutes: int = 60):
        """Run the orchestrator in a continuous loop."""
        logger.info(f"🔄 Starting continuous mode (interval: {interval_minutes}min)")
        
        while True:
            try:
                await self.run_crawl_cycle()
            except Exception as e:
                logger.error(f"❌ Cycle failed: {e}", exc_info=True)
            
            logger.info(f"⏳ Sleeping for {interval_minutes} minutes...")
            await asyncio.sleep(interval_minutes * 60)


async def main():
    """CLI entry point."""
    import sys
    
    init_db()
    logger.info("🗄️  Database initialized")
    
    orch = HKWatchHunterOrchestrator()
    
    if len(sys.argv) > 1 and sys.argv[1] == "daemon":
        await orch.run_continuous(interval_minutes=60)
    else:
        result = await orch.run_crawl_cycle()
        print(json.dumps(result, indent=2, default=str))
    
    await orch.close()


if __name__ == "__main__":
    asyncio.run(main())

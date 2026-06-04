"""
HK Watch Hunter - Analytics API
Market data, price trends, and platform statistics.
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.models.database import get_db, WatchListing, PriceRecord

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/market-overview")
async def market_overview(db: Session = Depends(get_db)):
    """Get overall market statistics."""
    total_listings = db.query(WatchListing).filter(WatchListing.is_active == True).count()
    
    avg_price = db.query(func.avg(WatchListing.price_hkd)).filter(
        WatchListing.is_active == True,
        WatchListing.price_hkd != None,
    ).scalar()
    
    hot_deals = db.query(WatchListing).filter(
        WatchListing.is_active == True,
        WatchListing.deal_label == "hot_deal",
    ).count()
    
    brand_counts = db.query(
        WatchListing.brand,
        func.count(WatchListing.id).label("count")
    ).filter(WatchListing.is_active == True).group_by(WatchListing.brand).order_by(func.count(WatchListing.id).desc()).limit(10).all()
    
    source_counts = db.query(
        WatchListing.source,
        func.count(WatchListing.id).label("count")
    ).filter(WatchListing.is_active == True).group_by(WatchListing.source).all()
    
    return {
        "total_active_listings": total_listings,
        "average_price_hkd": round(avg_price) if avg_price else 0,
        "hot_deals_count": hot_deals,
        "top_brands": [{"brand": b[0], "count": b[1]} for b in brand_counts if b[0]],
        "source_distribution": [{"source": s[0], "count": s[1]} for s in source_counts if s[0]],
        "updated_at": datetime.utcnow().isoformat(),
    }


@router.get("/price-trend/{brand}/{reference}")
async def price_trend(
    brand: str,
    reference: str,
    days: int = 90,
    db: Session = Depends(get_db)
):
    """Get price trend for a specific reference."""
    since = datetime.utcnow() - timedelta(days=days)
    
    records = db.query(PriceRecord).filter(
        func.lower(PriceRecord.brand) == brand.lower(),
        func.upper(PriceRecord.reference) == reference.upper(),
        PriceRecord.sold_date >= since,
    ).order_by(PriceRecord.sold_date).all()
    
    if not records:
        return {
            "brand": brand,
            "reference": reference,
            "message": "No transaction data available",
            "data": [],
        }
    
    return {
        "brand": brand,
        "reference": reference,
        "period_days": days,
        "data": [
            {
                "date": r.sold_date.isoformat() if r.sold_date else r.recorded_at.isoformat(),
                "price_hkd": r.price_hkd,
                "price_usd": r.price_usd,
                "condition": r.condition,
                "source": r.source,
            }
            for r in records
        ],
        "stats": {
            "avg": sum(r.price_hkd for r in records) // len(records),
            "min": min(r.price_hkd for r in records),
            "max": max(r.price_hkd for r in records),
            "sample_size": len(records),
        }
    }


@router.get("/heatmap")
async def get_price_heatmap(db: Session = Depends(get_db)):
    """Get price heatmap data by brand and reference."""
    results = db.query(
        WatchListing.brand,
        WatchListing.reference,
        func.avg(WatchListing.price_hkd).label("avg_price"),
        func.count(WatchListing.id).label("count"),
    ).filter(
        WatchListing.is_active == True,
        WatchListing.price_hkd != None,
        WatchListing.reference != None,
    ).group_by(WatchListing.brand, WatchListing.reference).all()
    
    return {
        "data": [
            {
                "brand": r[0],
                "reference": r[1],
                "avg_price_hkd": round(r[2]),
                "listing_count": r[3],
            }
            for r in results
        ]
    }

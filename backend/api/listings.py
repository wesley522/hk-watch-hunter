"""
HK Watch Hunter - Listings API
CRUD operations for watch listings.
"""

from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models.database import get_db, WatchListing

router = APIRouter(prefix="/listings", tags=["listings"])


class ListingUpdate(BaseModel):
    price_hkd: Optional[int] = None
    condition: Optional[str] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None


@router.get("/{listing_id}")
async def get_listing(listing_id: int, db: Session = Depends(get_db)):
    """Get a single watch listing by ID."""
    listing = db.query(WatchListing).filter(WatchListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing


@router.post("/{listing_id}/track-view")
async def track_view(listing_id: int, db: Session = Depends(get_db)):
    """Track a view on a listing."""
    listing = db.query(WatchListing).filter(WatchListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    # Update view count in raw_data
    raw = listing.raw_data or {}
    raw["view_count"] = raw.get("view_count", 0) + 1
    raw["last_viewed"] = datetime.utcnow().isoformat()
    listing.raw_data = raw
    db.commit()
    
    return {"success": True, "view_count": raw["view_count"]}


@router.get("/{listing_id}/price-history")
async def get_price_history(listing_id: int, db: Session = Depends(get_db)):
    """Get price history for a listing."""
    listing = db.query(WatchListing).filter(WatchListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    return {
        "listing_id": listing_id,
        "current_price_hkd": listing.price_hkd,
        "current_price_usd": listing.price_usd,
        "fair_market_value_hkd": listing.fair_market_value_hkd,
        "price_history": listing.price_history or [],
    }


@router.post("/{listing_id}/report")
async def report_listing(
    listing_id: int,
    reason: str = Query(..., description="Reason for reporting"),
    db: Session = Depends(get_db)
):
    """Report a listing (fake, sold, wrong info, etc.)."""
    listing = db.query(WatchListing).filter(WatchListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    raw = listing.raw_data or {}
    reports = raw.get("reports", [])
    reports.append({
        "reason": reason,
        "reported_at": datetime.utcnow().isoformat(),
    })
    raw["reports"] = reports
    listing.raw_data = raw
    
    # Auto-flag if multiple reports
    if len(reports) >= 3:
        listing.is_fake_flagged = True
    
    db.commit()
    
    return {"success": True, "message": "Report received. Thank you."}

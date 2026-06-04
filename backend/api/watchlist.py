"""
HK Watch Hunter - Watchlist & Alerts API
User watchlist management and alert preferences.
"""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models.database import get_db, User, UserWatchlist, UserAlert, WatchListing

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


class WatchlistItemCreate(BaseModel):
    listing_id: int
    notes: Optional[str] = None
    target_price_hkd: Optional[int] = None


class SavedSearchCreate(BaseModel):
    name: str
    filters: dict
    alert_channels: List[str] = ["push", "email"]


@router.get("/")
async def get_watchlist(user_id: int, db: Session = Depends(get_db)):
    """Get user's watchlist."""
    items = db.query(UserWatchlist).filter(UserWatchlist.user_id == user_id).all()
    return items


@router.post("/")
async def add_to_watchlist(
    item: WatchlistItemCreate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """Add a listing to watchlist."""
    # Check listing exists
    listing = db.query(WatchListing).filter(WatchListing.id == item.listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    # Check not already in watchlist
    existing = db.query(UserWatchlist).filter(
        UserWatchlist.user_id == user_id,
        UserWatchlist.listing_id == item.listing_id,
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Already in watchlist")
    
    watchlist_item = UserWatchlist(
        user_id=user_id,
        listing_id=item.listing_id,
        notes=item.notes,
        target_price_hkd=item.target_price_hkd,
    )
    db.add(watchlist_item)
    db.commit()
    db.refresh(watchlist_item)
    
    return watchlist_item


@router.delete("/{item_id}")
async def remove_from_watchlist(item_id: int, db: Session = Depends(get_db)):
    """Remove item from watchlist."""
    item = db.query(UserWatchlist).filter(UserWatchlist.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    db.delete(item)
    db.commit()
    return {"success": True}


@router.get("/alerts")
async def get_alerts(user_id: int, unread_only: bool = False, db: Session = Depends(get_db)):
    """Get user alerts."""
    query = db.query(UserAlert).filter(UserAlert.user_id == user_id)
    
    if unread_only:
        query = query.filter(UserAlert.read_at == None)
    
    alerts = query.order_by(UserAlert.created_at.desc()).all()
    return alerts


@router.post("/alerts/{alert_id}/read")
async def mark_alert_read(alert_id: int, db: Session = Depends(get_db)):
    """Mark alert as read."""
    alert = db.query(UserAlert).filter(UserAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.read_at = datetime.utcnow()
    db.commit()
    return {"success": True}


@router.post("/saved-searches")
async def create_saved_search(
    search: SavedSearchCreate,
    user_id: int,
    db: Session = Depends(get_db)
):
    """Create a saved search with alerts."""
    # Store as an alert with search_filters
    alert = UserAlert(
        user_id=user_id,
        listing_id=None,
        alert_type="saved_search",
        alert_title=search.name,
        alert_message=f"Saved search: {search.name}",
        search_filters=search.filters,
        threshold_percent=search.filters.get("threshold_percent", 10.0),
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    
    return alert

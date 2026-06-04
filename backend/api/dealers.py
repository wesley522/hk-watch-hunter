"""
HK Watch Hunter - Dealers API
Dealer profiles, reviews, and locations.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models.database import get_db, Dealer

router = APIRouter(prefix="/dealers", tags=["dealers"])


class DealerCreate(BaseModel):
    name: str
    dealer_type: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    district: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    phone: Optional[str] = None
    brands_carried: List[str] = []


@router.get("/")
async def list_dealers(
    district: Optional[str] = None,
    brand: Optional[str] = None,
    verified_only: bool = False,
    db: Session = Depends(get_db)
):
    """List all watch dealers in Hong Kong."""
    query = db.query(Dealer)
    
    if district:
        query = query.filter(Dealer.district.ilike(f"%{district}%"))
    
    if verified_only:
        query = query.filter(Dealer.verified == True)
    
    dealers = query.all()
    
    # Filter by brand if specified
    if brand:
        dealers = [d for d in dealers if brand in (d.brands_carried or [])]
    
    return dealers


@router.get("/{dealer_id}")
async def get_dealer(dealer_id: int, db: Session = Depends(get_db)):
    """Get dealer details."""
    dealer = db.query(Dealer).filter(Dealer.id == dealer_id).first()
    if not dealer:
        raise HTTPException(status_code=404, detail="Dealer not found")
    return dealer


@router.get("/{dealer_id}/inventory")
async def get_dealer_inventory(
    dealer_id: int,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get current inventory for a dealer."""
    from backend.models.database import WatchListing
    
    dealer = db.query(Dealer).filter(Dealer.id == dealer_id).first()
    if not dealer:
        raise HTTPException(status_code=404, detail="Dealer not found")
    
    inventory = db.query(WatchListing).filter(
        WatchListing.seller_name.ilike(f"%{dealer.name}%"),
        WatchListing.is_active == True,
    ).limit(limit).all()
    
    return {
        "dealer": dealer,
        "inventory_count": len(inventory),
        "inventory": inventory,
    }


@router.get("/map/nearby")
async def get_nearby_dealers(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    radius_km: float = Query(5.0, ge=0.1, le=50.0),
    db: Session = Depends(get_db)
):
    """Find dealers near a location."""
    # Simple bounding box query (production would use PostGIS)
    km_per_degree = 111.0
    lat_delta = radius_km / km_per_degree
    lng_delta = radius_km / (km_per_degree * __import__('math').cos(__import__('math').radians(lat)))
    
    dealers = db.query(Dealer).filter(
        Dealer.lat.between(lat - lat_delta, lat + lat_delta),
        Dealer.lng.between(lng - lng_delta, lng + lng_delta),
    ).all()
    
    return dealers

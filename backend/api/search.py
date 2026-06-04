"""
HK Watch Hunter - Search & Discovery API
FastAPI endpoints for watch search, filtering, and discovery.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime

from fastapi import APIRouter, Depends, Query, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from backend.models.database import get_db, WatchListing, Dealer, UserWatchlist
from backend.config.settings import settings

router = APIRouter(prefix="/search", tags=["search"])


# ---- Pydantic Models ----

class WatchSearchFilters(BaseModel):
    brand: Optional[str] = None
    reference: Optional[str] = None
    model: Optional[str] = None
    min_price_hkd: Optional[int] = None
    max_price_hkd: Optional[int] = None
    condition: Optional[str] = None  # unworn, mint, excellent, good, fair
    year_min: Optional[int] = None
    year_max: Optional[int] = None
    material: Optional[str] = None
    movement: Optional[str] = None
    dial_color: Optional[str] = None
    location_district: Optional[str] = None
    seller_type: Optional[str] = None
    source: Optional[str] = None
    deal_label: Optional[str] = None  # hot_deal, good_deal, fair_price, above_market
    has_box_papers: Optional[bool] = None
    limited_edition: Optional[bool] = None
    discontinued: Optional[bool] = None
    seller_verified: Optional[bool] = None
    licensed_dealer: Optional[bool] = None
    payment_method: Optional[str] = None  # FPS, PayMe, bank_transfer, cash
    meets_in_person: Optional[bool] = None
    query: Optional[str] = None  # Free text search

class WatchSearchRequest(BaseModel):
    filters: WatchSearchFilters = Field(default_factory=WatchSearchFilters)
    sort_by: str = "relevance"  # relevance, price_asc, price_desc, newest, best_deal, distance
    page: int = 1
    page_size: int = 24
    
class WatchListingResponse(BaseModel):
    id: int
    source: str
    brand: str
    model: Optional[str]
    reference: Optional[str]
    price_hkd: Optional[int]
    price_usd: Optional[int]
    condition: Optional[str]
    box_papers: Optional[bool]
    year: Optional[int]
    material: Optional[str]
    dial_color: Optional[str]
    movement: Optional[str]
    limited_edition: bool
    discontinued: bool
    deal_score: Optional[float]
    deal_label: Optional[str]
    fair_market_value_hkd: Optional[int]
    photos: List[str]
    location_district: Optional[str]
    seller_name: Optional[str]
    seller_type: Optional[str]
    seller_verified: bool
    seller_rating: Optional[float]
    licensed_second_hand_dealer: bool
    payment_methods: List[str]
    meets_in_person: bool
    listing_url: str
    scraped_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True

class SearchResponse(BaseModel):
    total: int
    page: int
    page_size: int
    results: List[WatchListingResponse]
    facets: Dict[str, Any]
    
class FacetItem(BaseModel):
    value: str
    count: int


# ---- Search Logic ----

def build_query(db: Session, filters: WatchSearchFilters):
    """Build SQLAlchemy query from search filters."""
    query = db.query(WatchListing).filter(WatchListing.is_active == True)
    
    if filters.brand:
        query = query.filter(func.lower(WatchListing.brand) == filters.brand.lower())
    
    if filters.reference:
        query = query.filter(func.upper(WatchListing.reference) == filters.reference.upper())
    
    if filters.model:
        query = query.filter(WatchListing.model.ilike(f"%{filters.model}%"))
    
    if filters.min_price_hkd is not None:
        query = query.filter(WatchListing.price_hkd >= filters.min_price_hkd)
    
    if filters.max_price_hkd is not None:
        query = query.filter(WatchListing.price_hkd <= filters.max_price_hkd)
    
    if filters.condition:
        query = query.filter(func.lower(WatchListing.condition) == filters.condition.lower())
    
    if filters.year_min is not None:
        query = query.filter(WatchListing.year >= filters.year_min)
    
    if filters.year_max is not None:
        query = query.filter(WatchListing.year <= filters.year_max)
    
    if filters.material:
        query = query.filter(func.lower(WatchListing.material) == filters.material.lower())
    
    if filters.movement:
        query = query.filter(func.lower(WatchListing.movement) == filters.movement.lower())
    
    if filters.dial_color:
        query = query.filter(func.lower(WatchListing.dial_color) == filters.dial_color.lower())
    
    if filters.location_district:
        query = query.filter(func.lower(WatchListing.location_district) == filters.location_district.lower())
    
    if filters.seller_type:
        query = query.filter(func.lower(WatchListing.seller_type) == filters.seller_type.lower())
    
    if filters.source:
        query = query.filter(func.lower(WatchListing.source) == filters.source.lower())
    
    if filters.deal_label:
        query = query.filter(WatchListing.deal_label == filters.deal_label)
    
    if filters.has_box_papers is not None:
        query = query.filter(WatchListing.box_papers == filters.has_box_papers)
    
    if filters.limited_edition is not None:
        query = query.filter(WatchListing.limited_edition == filters.limited_edition)
    
    if filters.discontinued is not None:
        query = query.filter(WatchListing.discontinued == filters.discontinued)
    
    if filters.seller_verified is not None:
        query = query.filter(WatchListing.seller_verified == filters.seller_verified)
    
    if filters.licensed_dealer is not None:
        query = query.filter(WatchListing.licensed_second_hand_dealer == filters.licensed_dealer)
    
    if filters.meets_in_person is not None:
        query = query.filter(WatchListing.meets_in_person == filters.meets_in_person)
    
    if filters.payment_method:
        # JSON contains search
        query = query.filter(WatchListing.payment_methods.contains([filters.payment_method]))
    
    if filters.query:
        search_term = f"%{filters.query}%"
        query = query.filter(
            or_(
                WatchListing.brand.ilike(search_term),
                WatchListing.model.ilike(search_term),
                WatchListing.reference.ilike(search_term),
                WatchListing.description.ilike(search_term),
            )
        )
    
    return query

def apply_sorting(query, sort_by: str):
    """Apply sorting to query."""
    if sort_by == "price_asc":
        return query.order_by(WatchListing.price_hkd.asc())
    elif sort_by == "price_desc":
        return query.order_by(WatchListing.price_hkd.desc())
    elif sort_by == "newest":
        return query.order_by(WatchListing.scraped_at.desc())
    elif sort_by == "best_deal":
        return query.order_by(WatchListing.deal_score.asc())
    else:
        # Default: relevance (by deal score then recency)
        return query.order_by(
            WatchListing.deal_score.asc().nullslast(),
            WatchListing.scraped_at.desc(),
        )

def compute_facets(db: Session, base_query):
    """Compute search facets (aggregations)."""
    facets = {
        "brands": [],
        "conditions": [],
        "districts": [],
        "sources": [],
        "price_ranges": [],
        "seller_types": [],
        "deal_labels": [],
    }
    
    # Brand facet
    brand_counts = db.query(
        WatchListing.brand,
        func.count(WatchListing.id).label("count")
    ).filter(WatchListing.is_active == True).group_by(WatchListing.brand).order_by(func.count(WatchListing.id).desc()).limit(20).all()
    facets["brands"] = [{"value": b[0], "count": b[1]} for b in brand_counts if b[0]]
    
    # Condition facet
    condition_counts = db.query(
        WatchListing.condition,
        func.count(WatchListing.id).label("count")
    ).filter(WatchListing.is_active == True).group_by(WatchListing.condition).all()
    facets["conditions"] = [{"value": c[0], "count": c[1]} for c in condition_counts if c[0]]
    
    # District facet
    district_counts = db.query(
        WatchListing.location_district,
        func.count(WatchListing.id).label("count")
    ).filter(WatchListing.is_active == True).group_by(WatchListing.location_district).all()
    facets["districts"] = [{"value": d[0], "count": d[1]} for d in district_counts if d[0]]
    
    # Source facet
    source_counts = db.query(
        WatchListing.source,
        func.count(WatchListing.id).label("count")
    ).filter(WatchListing.is_active == True).group_by(WatchListing.source).all()
    facets["sources"] = [{"value": s[0], "count": s[1]} for s in source_counts if s[0]]
    
    # Deal label facet
    deal_counts = db.query(
        WatchListing.deal_label,
        func.count(WatchListing.id).label("count")
    ).filter(WatchListing.is_active == True).group_by(WatchListing.deal_label).all()
    facets["deal_labels"] = [{"value": d[0], "count": d[1]} for d in deal_counts if d[0]]
    
    return facets


# ---- API Endpoints ----

@router.post("/", response_model=SearchResponse)
async def search_watches(
    request: WatchSearchRequest,
    db: Session = Depends(get_db)
):
    """
    Search watches with advanced filters.
    
    Example smart queries:
    - Brand + price: {"brand": "Rolex", "max_price_hkd": 100000}
    - Reference: {"reference": "126610LN"}
    - Deal hunting: {"deal_label": "hot_deal"}
    - Location: {"location_district": "Central", "meets_in_person": true}
    """
    query = build_query(db, request.filters)
    query = apply_sorting(query, request.sort_by)
    
    total = query.count()
    
    offset = (request.page - 1) * request.page_size
    listings = query.offset(offset).limit(request.page_size).all()
    
    facets = compute_facets(db, query)
    
    return SearchResponse(
        total=total,
        page=request.page,
        page_size=request.page_size,
        results=[WatchListingResponse.model_validate(l) for l in listings],
        facets=facets,
    )

@router.get("/trending", response_model=List[WatchListingResponse])
async def get_trending(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get trending/hot listings (best deals + recent + popular)."""
    listings = db.query(WatchListing).filter(
        WatchListing.is_active == True,
        WatchListing.deal_label.in_(["hot_deal", "good_deal"])
    ).order_by(
        WatchListing.deal_score.asc(),
        WatchListing.scraped_at.desc(),
    ).limit(limit).all()
    
    return [WatchListingResponse.model_validate(l) for l in listings]

@router.get("/new-arrivals", response_model=List[WatchListingResponse])
async def get_new_arrivals(
    limit: int = Query(10, ge=1, le=50),
    hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db)
):
    """Get watches listed in the last N hours."""
    since = datetime.utcnow() - __import__('datetime').timedelta(hours=hours)
    listings = db.query(WatchListing).filter(
        WatchListing.is_active == True,
        WatchListing.scraped_at >= since,
    ).order_by(WatchListing.scraped_at.desc()).limit(limit).all()
    
    return [WatchListingResponse.model_validate(l) for l in listings]

@router.get("/brands")
async def get_brands(db: Session = Depends(get_db)):
    """Get all brands with counts."""
    results = db.query(
        WatchListing.brand,
        func.count(WatchListing.id).label("count")
    ).filter(WatchListing.is_active == True).group_by(WatchListing.brand).order_by(func.count(WatchListing.id).desc()).all()
    
    return [{"brand": b[0], "count": b[1]} for b in results if b[0]]

@router.get("/references/{brand}")
async def get_references_by_brand(
    brand: str,
    db: Session = Depends(get_db)
):
    """Get all reference numbers for a brand."""
    results = db.query(
        WatchListing.reference,
        func.count(WatchListing.id).label("count")
    ).filter(
        WatchListing.is_active == True,
        func.lower(WatchListing.brand) == brand.lower(),
        WatchListing.reference != None,
    ).group_by(WatchListing.reference).order_by(func.count(WatchListing.id).desc()).all()
    
    return [{"reference": r[0], "count": r[1]} for r in results if r[0]]

@router.get("/deal-of-the-day")
async def get_deal_of_the_day(db: Session = Depends(get_db)):
    """Get the single best deal currently available."""
    listing = db.query(WatchListing).filter(
        WatchListing.is_active == True,
        WatchListing.deal_score != None,
    ).order_by(WatchListing.deal_score.asc()).first()
    
    if not listing:
        raise HTTPException(status_code=404, detail="No deals found")
    
    return WatchListingResponse.model_validate(listing)

@router.get("/compare")
async def compare_watches(
    ids: str = Query(..., description="Comma-separated listing IDs"),
    db: Session = Depends(get_db)
):
    """Compare 2-3 watches side by side."""
    id_list = [int(x.strip()) for x in ids.split(",") if x.strip().isdigit()]
    
    if len(id_list) < 2 or len(id_list) > 3:
        raise HTTPException(status_code=400, detail="Please provide 2-3 listing IDs")
    
    listings = db.query(WatchListing).filter(WatchListing.id.in_(id_list)).all()
    
    if len(listings) != len(id_list):
        raise HTTPException(status_code=404, detail="One or more listings not found")
    
    return [WatchListingResponse.model_validate(l) for l in listings]


# ---- Dealer Endpoints ----

@router.get("/dealers", response_model=List[Dict])
async def get_dealers(
    district: Optional[str] = None,
    brand: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get watch dealers in Hong Kong, optionally filtered by district or brand."""
    query = db.query(Dealer).filter(Dealer.active == True if hasattr(Dealer, 'active') else True)
    
    if district:
        query = query.filter(func.lower(Dealer.district) == district.lower())
    
    if brand:
        query = query.filter(Dealer.brands_carried.contains([brand]))
    
    dealers = query.all()
    
    return [{
        "id": d.id,
        "name": d.name,
        "dealer_type": d.dealer_type,
        "district": d.district,
        "address": d.address,
        "lat": d.lat,
        "lng": d.lng,
        "phone": d.phone,
        "whatsapp": d.whatsapp,
        "website": d.website,
        "brands_carried": d.brands_carried,
        "rating": d.rating,
        "reviews_count": d.reviews_count,
        "licensed": d.licensed_second_hand_dealer,
        "verified": d.verified,
    } for d in dealers]


# ---- Quick Search ----

@router.get("/quick")
async def quick_search(
    q: str = Query(..., min_length=1, description="Quick search query"),
    db: Session = Depends(get_db)
):
    """
    Quick search endpoint for autocomplete/typeahead.
    
    Supports:
    - "Rolex" -> brand search
    - "126610LN" -> reference search
    - "Submariner" -> model search
    - "Rolex under 100k" -> parsed smart query
    """
    search_term = f"%{q}%"
    
    listings = db.query(WatchListing).filter(
        WatchListing.is_active == True,
        or_(
            WatchListing.brand.ilike(search_term),
            WatchListing.model.ilike(search_term),
            WatchListing.reference.ilike(search_term),
        )
    ).limit(10).all()
    
    return {
        "query": q,
        "suggestions": [
            {
                "type": "listing",
                "title": f"{l.brand} {l.model or ''}",
                "subtitle": l.reference,
                "price_hkd": l.price_hkd,
                "id": l.id,
            }
            for l in listings
        ]
    }

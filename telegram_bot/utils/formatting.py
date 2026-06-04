"""
HK Watch Hunter - Telegram Bot Formatting Utilities
"""

from typing import Dict, Optional


def format_price(hkd: Optional[int]) -> str:
    """Format price in HKD."""
    if not hkd:
        return "N/A"
    
    if hkd >= 1_000_000:
        return f"HKD {hkd / 1_000_000:.1f}M"
    elif hkd >= 1000:
        return f"HKD {hkd:,}"
    return f"HKD {hkd}"


def format_listing_card(listing: Dict, index: int = 0) -> str:
    """Format a watch listing as a compact Telegram card."""
    lines = []
    
    # Index and deal badge
    deal_emoji = ""
    deal_label = listing.get("deal_label", "")
    if deal_label == "hot_deal":
        deal_emoji = "🔥 "
    elif deal_label == "good_deal":
        deal_emoji = "👍 "
    
    # Header
    brand = listing.get("brand", "Unknown")
    model = listing.get("model", "")
    ref = listing.get("reference", "")
    
    lines.append(f"{deal_emoji}*{brand}* {model}")
    if ref:
        lines.append(f"   Ref: `{ref}`")
    
    # Price
    price_hkd = listing.get("price_hkd")
    price_usd = listing.get("price_usd")
    fmv = listing.get("fair_market_value_hkd")
    
    if price_hkd:
        price_line = f"   💰 *{format_price(price_hkd)}*"
        if price_usd:
            price_line += f" (~USD {price_usd:,})"
        lines.append(price_line)
    
    if fmv and price_hkd:
        savings = fmv - price_hkd
        deal_score = listing.get("deal_score")
        if savings > 0 and deal_score and deal_score < 0:
            lines.append(f"   💵 Save {format_price(savings)} ({abs(deal_score):.1f}% below market)")
    
    # Meta
    condition = listing.get("condition", "")
    district = listing.get("location_district", "")
    seller = listing.get("seller_name", "")
    source = listing.get("source", "")
    
    meta_parts = []
    if condition:
        meta_parts.append(condition.title())
    if district:
        meta_parts.append(f"📍 {district}")
    if seller:
        meta_parts.append(f"🏪 {seller}")
    if source:
        meta_parts.append(f"📡 {source}")
    
    if meta_parts:
        lines.append(f"   {' | '.join(meta_parts)}")
    
    # Verification badges
    badges = []
    if listing.get("seller_verified"):
        badges.append("✓ Verified")
    if listing.get("licensed_second_hand_dealer"):
        badges.append("🛡️ Licensed")
    if listing.get("limited_edition"):
        badges.append("💎 Limited")
    if listing.get("discontinued"):
        badges.append("🏁 Discontinued")
    
    if badges:
        lines.append(f"   {' | '.join(badges)}")
    
    return "\n".join(lines)


def format_deal_badge(deal_label: Optional[str]) -> str:
    """Format deal label as emoji + text."""
    badges = {
        "hot_deal": "🔥 Hot Deal",
        "good_deal": "👍 Good Deal",
        "fair_price": "⚖️ Fair Price",
        "above_market": "📈 Above Market",
        "overpriced": "⚠️ Overpriced",
    }
    return badges.get(deal_label, "")


def truncate_text(text: str, max_length: int = 4000) -> str:
    """Truncate text to fit Telegram message limits."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def escape_markdown(text: str) -> str:
    """Escape Markdown special characters."""
    chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in chars:
        text = text.replace(char, f"\\{char}")
    return text

"""
HK Watch Hunter - Telegram Bot Text Message Handler
Handle free-form text messages (quick search, price queries, references).
"""

import logging
import re
from typing import Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_bot.commands.price import quick_price_lookup
from telegram_bot.commands.search import _perform_search
from telegram_bot.bot.config import config

logger = logging.getLogger(__name__)

# Reference number patterns
REF_PATTERN = re.compile(r"\b\d{4,6}[A-Z]{0,3}\b|\b\d{4}/\d[A-Z]+\b")
# Price pattern: "under 100k", "< 50000"
PRICE_PATTERN = re.compile(r"(?:under|below|less than|<)\s*(\d+)[kK]?", re.IGNORECASE)


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming text messages."""
    text = update.message.text.strip()
    user_id = update.effective_user.id
    
    logger.info(f"Message from {user_id}: {text}")
    
    # Check if it's a reference number
    refs = REF_PATTERN.findall(text.upper())
    if refs and len(text) < 20:
        # Likely a reference query
        await quick_price_lookup(update, context, refs[0])
        return
    
    # Check for brand + price combo
    brand_match = _extract_brand(text)
    price_match = PRICE_PATTERN.search(text)
    
    if brand_match or price_match:
        await _handle_smart_search(update, text, brand_match, price_match)
        return
    
    # Generic search
    await _handle_generic_search(update, text)


def _extract_brand(text: str) -> Optional[str]:
    """Extract brand name from text."""
    text_lower = text.lower()
    for brand in config.POPULAR_BRANDS:
        if brand.lower() in text_lower:
            return brand
    return None


async def _handle_smart_search(update: Update, text: str, brand: Optional[str], price_match):
    """Handle smart search like 'Rolex under 100k'."""
    max_price = None
    if price_match:
        price_val = int(price_match.group(1))
        if price_val < 1000:
            price_val *= 1000  # "100k" -> 100000
        max_price = price_val
    
    filters = {
        "brand": brand,
        "max_price_hkd": max_price or config.DEFAULT_MAX_PRICE_HKD,
        "condition": None,
        "district": None,
        "page": 1,
    }
    
    search_text = f"🔍 *Searching:*\n"
    if brand:
        search_text += f"Brand: *{brand}*\n"
    if max_price:
        search_text += f"Max Price: *HKD {max_price:,}*\n"
    
    msg = await update.message.reply_text(
        search_text + "\nSearching...",
        parse_mode="Markdown",
    )
    
    await _perform_search(msg, None, filters, page=1, edit=False)


async def _handle_generic_search(update: Update, text: str):
    """Handle generic text as a search query."""
    filters = {
        "brand": None,
        "max_price_hkd": config.DEFAULT_MAX_PRICE_HKD,
        "condition": None,
        "district": None,
        "query": text,
        "page": 1,
    }
    
    await _perform_search(update.message, None, filters, page=1, edit=False)

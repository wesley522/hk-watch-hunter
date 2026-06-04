"""
HK Watch Hunter - Telegram Bot Search Commands
Advanced search with inline filters and pagination.
"""

import logging
from typing import Optional

import httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler

from telegram_bot.bot.config import config
from telegram_bot.utils.formatting import format_price, format_listing_card
from telegram_bot.keyboards.search import build_search_keyboard, build_results_keyboard

logger = logging.getLogger(__name__)

# Conversation states
SEARCH_BRAND, SEARCH_PRICE, SEARCH_CONDITION = range(3)

# In-memory user search state (use Redis in production)
user_search_state: dict = {}


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /search command — start interactive search."""
    user_id = update.effective_user.id
    user_search_state[user_id] = {
        "brand": None,
        "max_price_hkd": config.DEFAULT_MAX_PRICE_HKD,
        "condition": None,
        "district": None,
        "page": 1,
    }
    
    text = (
        "🔍 *Advanced Search*\n\n"
        "Select your filters step by step, or just type a quick search query.\n\n"
        "*Step 1: Choose Brand*"
    )
    
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=build_search_keyboard(step="brand"),
    )
    
    return SEARCH_BRAND


async def search_brand_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle brand selection."""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    brand = query.data.replace("search_brand_", "")
    
    if brand == "any":
        brand = None
    
    user_search_state[user_id]["brand"] = brand
    
    text = (
        f"🔍 *Advanced Search*\n\n"
        f"Brand: *{brand or 'Any'}*\n\n"
        f"*Step 2: Max Price (HKD)*"
    )
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=build_search_keyboard(step="price"),
    )
    
    return SEARCH_PRICE


async def search_price_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle price selection."""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    price_str = query.data.replace("search_price_", "")
    
    if price_str == "any":
        max_price = config.DEFAULT_MAX_PRICE_HKD
    else:
        max_price = int(price_str)
    
    user_search_state[user_id]["max_price_hkd"] = max_price
    
    text = (
        f"🔍 *Advanced Search*\n\n"
        f"Brand: *{user_search_state[user_id].get('brand') or 'Any'}*\n"
        f"Max Price: *{format_price(max_price)}*\n\n"
        f"*Step 3: Condition*"
    )
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=build_search_keyboard(step="condition"),
    )
    
    return SEARCH_CONDITION


async def search_condition_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle condition selection."""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    condition = query.data.replace("search_cond_", "")
    
    if condition == "any":
        condition = None
    
    user_search_state[user_id]["condition"] = condition
    
    text = (
        f"🔍 *Advanced Search*\n\n"
        f"Brand: *{user_search_state[user_id].get('brand') or 'Any'}*\n"
        f"Max Price: *{format_price(user_search_state[user_id]['max_price_hkd'])}*\n"
        f"Condition: *{condition or 'Any'}*\n\n"
        f"Ready to search? 👇"
    )
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔍 Search Now", callback_data="search_go")],
        [InlineKeyboardButton("⬅️ Back to Brand", callback_data="search_back_brand")],
        [InlineKeyboardButton("❌ Cancel", callback_data="search_cancel")],
    ])
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=keyboard,
    )
    
    return SEARCH_CONDITION


async def search_execute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Execute the search with collected filters."""
    query = update.callback_query
    await query.answer("🔍 Searching...")
    
    user_id = update.effective_user.id
    filters = user_search_state.get(user_id, {})
    
    await _perform_search(query, context, filters, page=1, edit=True)
    
    return ConversationHandler.END


async def search_pagination(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle pagination."""
    query = update.callback_query
    await query.answer()
    
    # Parse callback data: page_2 or page_next_2
    data = query.data.replace("page_", "")
    if data.startswith("next_"):
        page = int(data.replace("next_", "")) + 1
    elif data.startswith("prev_"):
        page = int(data.replace("prev_", "")) - 1
    else:
        page = int(data)
    
    user_id = update.effective_user.id
    filters = user_search_state.get(user_id, {})
    filters["page"] = page
    
    await _perform_search(query, context, filters, page=page, edit=True)


async def _perform_search(
    query_or_message,
    context: ContextTypes.DEFAULT_TYPE,
    filters: dict,
    page: int = 1,
    edit: bool = False,
):
    """Perform the actual API search."""
    try:
        search_filters = {
            "brand": filters.get("brand"),
            "max_price_hkd": filters.get("max_price_hkd"),
            "condition": filters.get("condition"),
            "location_district": filters.get("district"),
        }
        search_filters = {k: v for k, v in search_filters.items() if v is not None}
        
        # In production: call actual API
        # async with httpx.AsyncClient() as client:
        #     response = await client.post(
        #         f"{config.API_BASE_URL}/search/",
        #         json={
        #             "filters": search_filters,
        #             "sort_by": "best_deal",
        #             "page": page,
        #             "page_size": config.RESULTS_PER_PAGE,
        #         },
        #         timeout=config.API_TIMEOUT,
        #     )
        #     data = response.json()
        
        # Demo data
        demo_results = [
            {
                "id": i + (page - 1) * config.RESULTS_PER_PAGE,
                "brand": filters.get("brand") or "Rolex",
                "model": "Submariner Date",
                "reference": "126610LN",
                "price_hkd": 75000 + i * 2000,
                "price_usd": 9600 + i * 250,
                "condition": "excellent",
                "deal_label": "hot_deal" if i == 0 else "fair_price",
                "deal_score": -12.5 if i == 0 else 2.0,
                "fair_market_value_hkd": 85000,
                "photos": [],
                "location_district": "Central",
                "seller_name": f"HK Luxury Watches {i+1}",
                "seller_verified": i % 2 == 0,
                "licensed_second_hand_dealer": i % 3 == 0,
                "source": "chrono24" if i % 2 == 0 else "carousell_hk",
                "scraped_at": "2026-06-04T10:00:00Z",
            }
            for i in range(config.RESULTS_PER_PAGE)
        ]
        
        data = {
            "total": 47,
            "page": page,
            "page_size": config.RESULTS_PER_PAGE,
            "results": demo_results,
        }
        
        total = data.get("total", 0)
        results = data.get("results", [])
        total_pages = (total + config.RESULTS_PER_PAGE - 1) // config.RESULTS_PER_PAGE
        
        if not results:
            text = "😔 No watches found matching your criteria.\n\nTry adjusting your filters."
            if edit:
                await query_or_message.edit_message_text(text)
            else:
                await query_or_message.reply_text(text)
            return
        
        # Build response
        lines = [
            f"🔍 *Search Results*\n",
            f"Found *{total}* watches | Page *{page}* of *{total_pages}*\n",
        ]
        
        for i, listing in enumerate(results):
            lines.append(format_listing_card(listing, index=i + 1 + (page - 1) * config.RESULTS_PER_PAGE))
            lines.append("")  # Empty line between listings
        
        text = "\n".join(lines)
        
        # Build pagination keyboard
        nav_buttons = []
        if page > 1:
            nav_buttons.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"page_prev_{page}"))
        if page < total_pages:
            nav_buttons.append(InlineKeyboardButton("Next ➡️", callback_data=f"page_next_{page}"))
        
        action_buttons = [
            InlineKeyboardButton("🔍 New Search", callback_data="menu_search"),
            InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start"),
        ]
        
        keyboard = InlineKeyboardMarkup([
            nav_buttons,
            action_buttons,
        ])
        
        if edit:
            await query_or_message.edit_message_text(
                text,
                parse_mode="Markdown",
                reply_markup=keyboard,
                disable_web_page_preview=True,
            )
        else:
            await query_or_message.reply_text(
                text,
                parse_mode="Markdown",
                reply_markup=keyboard,
                disable_web_page_preview=True,
            )
            
    except Exception as e:
        logger.error(f"Search error: {e}")
        text = "❌ Sorry, search failed. Please try again."
        if edit:
            await query_or_message.edit_message_text(text)
        else:
            await query_or_message.reply_text(text)

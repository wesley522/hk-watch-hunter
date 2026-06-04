"""
HK Watch Hunter - Telegram Bot Inline Keyboards
Build interactive keyboards for search and navigation.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from telegram_bot.bot.config import config


def build_search_keyboard(step: str) -> InlineKeyboardMarkup:
    """Build keyboard for search flow."""
    
    if step == "brand":
        buttons = []
        brands = config.POPULAR_BRANDS[:12]  # Show top 12
        for i in range(0, len(brands), 3):
            row = [
                InlineKeyboardButton(b, callback_data=f"search_brand_{b}")
                for b in brands[i:i+3]
            ]
            buttons.append(row)
        
        buttons.append([InlineKeyboardButton("Any Brand", callback_data="search_brand_any")])
        buttons.append([InlineKeyboardButton("❌ Cancel", callback_data="search_cancel")])
        return InlineKeyboardMarkup(buttons)
    
    elif step == "price":
        price_ranges = [
            ("Under HKD 50k", 50000),
            ("Under HKD 100k", 100000),
            ("Under HKD 200k", 200000),
            ("Under HKD 500k", 500000),
            ("Under HKD 1M", 1000000),
            ("Under HKD 5M", 5000000),
        ]
        buttons = [
            [InlineKeyboardButton(label, callback_data=f"search_price_{value}")]
            for label, value in price_ranges
        ]
        buttons.append([InlineKeyboardButton("Any Price", callback_data="search_price_any")])
        buttons.append([InlineKeyboardButton("⬅️ Back", callback_data="search_back_brand")])
        return InlineKeyboardMarkup(buttons)
    
    elif step == "condition":
        buttons = [
            [InlineKeyboardButton(c.title(), callback_data=f"search_cond_{c}")]
            for c in config.CONDITIONS
        ]
        buttons.append([InlineKeyboardButton("Any Condition", callback_data="search_cond_any")])
        buttons.append([InlineKeyboardButton("⬅️ Back", callback_data="search_back_price")])
        return InlineKeyboardMarkup(buttons)
    
    return InlineKeyboardMarkup([])


def build_results_keyboard(listing_id: int, source: str) -> InlineKeyboardMarkup:
    """Build action keyboard for a listing result."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📋 Add to Watchlist", callback_data=f"wl_add_{listing_id}"),
            InlineKeyboardButton("🔔 Set Alert", callback_data=f"alert_ref_{listing_id}"),
        ],
        [
            InlineKeyboardButton("🔗 View Listing", url=f"https://example.com/listing/{listing_id}"),
        ],
    ])


def build_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Build main menu keyboard."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔍 Search", callback_data="menu_search"),
            InlineKeyboardButton("🔥 Hot Deals", callback_data="menu_hotdeals"),
        ],
        [
            InlineKeyboardButton("💰 Price Check", callback_data="menu_price"),
            InlineKeyboardButton("📈 Trending", callback_data="menu_trending"),
        ],
        [
            InlineKeyboardButton("📋 Watchlist", callback_data="menu_watchlist"),
            InlineKeyboardButton("🔔 Alerts", callback_data="menu_alerts"),
        ],
        [
            InlineKeyboardButton("🏪 Dealers", callback_data="menu_dealers"),
            InlineKeyboardButton("❓ Help", callback_data="menu_help"),
        ],
    ])


def build_pagination_keyboard(current_page: int, total_pages: int) -> InlineKeyboardMarkup:
    """Build pagination navigation."""
    buttons = []
    
    nav_row = []
    if current_page > 1:
        nav_row.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"page_prev_{current_page}"))
    if current_page < total_pages:
        nav_row.append(InlineKeyboardButton("Next ➡️", callback_data=f"page_next_{current_page}"))
    
    if nav_row:
        buttons.append(nav_row)
    
    buttons.append([
        InlineKeyboardButton("🔍 New Search", callback_data="menu_search"),
        InlineKeyboardButton("🏠 Menu", callback_data="menu_start"),
    ])
    
    return InlineKeyboardMarkup(buttons)


def build_alert_type_keyboard() -> InlineKeyboardMarkup:
    """Build alert type selection keyboard."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📉 Price Drop", callback_data="alert_type_price_drop")],
        [InlineKeyboardButton("🆕 New Listing", callback_data="alert_type_new_listing")],
        [InlineKeyboardButton("💎 Rare Piece", callback_data="alert_type_rare")],
        [InlineKeyboardButton("🔥 Below Market", callback_data="alert_type_below_market")],
        [InlineKeyboardButton("❌ Cancel", callback_data="menu_alerts")],
    ])

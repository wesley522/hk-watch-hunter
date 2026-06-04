"""
HK Watch Hunter - Telegram Bot Watchlist Commands
Save, view, and manage personal watchlist.
"""

import logging
from typing import Dict, List

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_bot.utils.formatting import format_price

logger = logging.getLogger(__name__)

# In-memory watchlist (use database in production)
user_watchlists: Dict[int, List[dict]] = {}


async def watchlist_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /watchlist command."""
    user_id = update.effective_user.id
    watchlist = user_watchlists.get(user_id, [])
    
    if not watchlist:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔍 Search Watches", callback_data="menu_search")],
            [InlineKeyboardButton("🔥 Browse Hot Deals", callback_data="menu_hotdeals")],
        ])
        
        await update.message.reply_text(
            "📋 *Your Watchlist*\n\n"
            "Your watchlist is empty.\n\n"
            "Search for watches and tap 'Add to Watchlist' to save them here.\n"
            "I'll alert you when prices drop!",
            parse_mode="Markdown",
            reply_markup=keyboard,
        )
        return
    
    text = f"📋 *Your Watchlist* ({len(watchlist)} items)\n\n"
    
    for i, item in enumerate(watchlist[:10], 1):
        price = item.get("price_hkd", 0)
        target = item.get("target_price_hkd")
        
        status = ""
        if target and price <= target:
            status = " 🎯 *TARGET REACHED!*"
        
        text += (
            f"{i}. *{item['brand']}* {item.get('model', '')}\n"
            f"   Ref: `{item.get('reference', 'N/A')}`\n"
            f"   Price: {format_price(price)}{status}\n"
            f"   Source: {item.get('source', 'Unknown')}\n\n"
        )
    
    if len(watchlist) > 10:
        text += f"_... and {len(watchlist) - 10} more items_\n"
    
    # Build keyboard with remove buttons
    keyboard_rows = []
    for item in watchlist[:5]:
        keyboard_rows.append([
            InlineKeyboardButton(
                f"❌ Remove {item['brand']} {item.get('reference', '')}",
                callback_data=f"wl_remove_{item.get('id', 0)}"
            )
        ])
    
    keyboard_rows.append([
        InlineKeyboardButton("🗑️ Clear All", callback_data="wl_clear"),
        InlineKeyboardButton("🔍 Search More", callback_data="menu_search"),
    ])
    
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard_rows),
    )


async def watchlist_add_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle add to watchlist callback."""
    query = update.callback_query
    await query.answer("✅ Added to watchlist!")
    
    user_id = update.effective_user.id
    data = query.data.replace("wl_add_", "")
    
    # Parse reference or listing ID
    # For now, use demo data
    if user_id not in user_watchlists:
        user_watchlists[user_id] = []
    
    # Check if already in watchlist
    existing = [w for w in user_watchlists[user_id] if w.get("reference") == data]
    if existing:
        await query.edit_message_text(
            f"⚠️ *{data}* is already in your watchlist!",
            parse_mode="Markdown",
        )
        return
    
    # Add to watchlist
    user_watchlists[user_id].append({
        "id": len(user_watchlists[user_id]) + 1,
        "brand": "Rolex",  # Would look up from API
        "model": "Submariner Date",
        "reference": data,
        "price_hkd": 75000,
        "price_usd": 9600,
        "source": "HK Watch Hunter",
        "added_at": __import__('datetime').datetime.utcnow().isoformat(),
        "target_price_hkd": None,
    })
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 View Watchlist", callback_data="menu_watchlist")],
        [InlineKeyboardButton("🔍 Continue Searching", callback_data="menu_search")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
    ])
    
    await query.edit_message_text(
        f"✅ *Added to Watchlist*\n\n"
        f"`{data}` has been saved.\n\n"
        f"I'll notify you when:\n"
        f"• Price drops\n"
        f"• A better deal appears\n"
        f"• The watch sells out\n\n"
        f"You have *{len(user_watchlists[user_id])}* item(s) in your watchlist.",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )


async def watchlist_remove_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle remove from watchlist callback."""
    query = update.callback_query
    await query.answer("❌ Removed")
    
    user_id = update.effective_user.id
    item_id = int(query.data.replace("wl_remove_", ""))
    
    if user_id in user_watchlists:
        user_watchlists[user_id] = [
            w for w in user_watchlists[user_id] if w.get("id") != item_id
        ]
    
    # Refresh watchlist view
    await watchlist_command(update, context)


async def watchlist_clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clear entire watchlist."""
    query = update.callback_query
    await query.answer("🗑️ Watchlist cleared")
    
    user_id = update.effective_user.id
    user_watchlists[user_id] = []
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔍 Search Watches", callback_data="menu_search")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
    ])
    
    await query.edit_message_text(
        "🗑️ *Watchlist Cleared*\n\n"
        "Your watchlist is now empty.\n\n"
        "Start searching to build a new one!",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )

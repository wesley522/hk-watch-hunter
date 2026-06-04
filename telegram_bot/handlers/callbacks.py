"""
HK Watch Hunter - Telegram Bot Callback Handler
Handle inline keyboard button presses.
"""

import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_bot.commands.start import start_command, help_command
from telegram_bot.commands.search import search_command, search_execute
from telegram_bot.commands.price import price_command
from telegram_bot.commands.watchlist import watchlist_command
from telegram_bot.commands.alerts import alerts_command
from telegram_bot.commands.trending import trending_command, hot_deals_command
from telegram_bot.commands.dealers import dealers_command
from telegram_bot.keyboards.search import build_main_menu_keyboard

logger = logging.getLogger(__name__)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle generic callback queries."""
    query = update.callback_query
    data = query.data
    
    logger.info(f"Callback from {update.effective_user.id}: {data}")
    
    # Menu navigation
    if data == "menu_start":
        await query.answer("🏠 Main Menu")
        await query.edit_message_text(
            "🇭🇰 *HK Watch Hunter*\n\n"
            "What would you like to do?",
            parse_mode="Markdown",
            reply_markup=build_main_menu_keyboard(),
        )
    
    elif data == "menu_search":
        await query.answer("🔍 Search")
        await search_command(update, context)
    
    elif data == "menu_hotdeals":
        await query.answer("🔥 Hot Deals")
        await hot_deals_command(update, context)
    
    elif data == "menu_price":
        await query.answer("💰 Price Check")
        text = (
            "💰 *Price Check*\n\n"
            "Send me a reference number to check its fair market value.\n\n"
            "*Examples:*\n"
            "`126610LN` — Rolex Submariner\n"
            "`5711/1A` — Patek Nautilus\n"
            "`15202ST` — AP Royal Oak\n\n"
            "Or use /price <reference>"
        )
        await query.edit_message_text(text, parse_mode="Markdown")
    
    elif data == "menu_trending":
        await query.answer("📈 Trending")
        await trending_command(update, context)
    
    elif data == "menu_watchlist":
        await query.answer("📋 Watchlist")
        await watchlist_command(update, context)
    
    elif data == "menu_alerts":
        await query.answer("🔔 Alerts")
        await alerts_command(update, context)
    
    elif data == "menu_dealers":
        await query.answer("🏪 Dealers")
        await dealers_command(update, context)
    
    elif data == "menu_help":
        await query.answer("❓ Help")
        await help_command(update, context)
    
    else:
        await query.answer("Processing...")
        logger.warning(f"Unhandled callback: {data}")


async def handle_listing_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle listing detail callback."""
    query = update.callback_query
    await query.answer()
    
    listing_id = query.data.replace("listing_", "")
    
    # In production: fetch from API
    text = (
        f"⌚ *Watch Details*\n\n"
        f"Reference: `{listing_id}`\n\n"
        f"(Full details would be fetched from the API)\n\n"
        f"*Actions:*"
    )
    
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📋 Add to Watchlist", callback_data=f"wl_add_{listing_id}"),
            InlineKeyboardButton("🔔 Set Price Alert", callback_data=f"alert_ref_{listing_id}"),
        ],
        [
            InlineKeyboardButton("🔗 Open Listing", url=f"https://example.com/listing/{listing_id}"),
        ],
        [InlineKeyboardButton("⬅️ Back to Results", callback_data="menu_search")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
    ])
    
    await query.edit_message_text(text, parse_mode="Markdown", reply_markup=keyboard)


async def handle_compare(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle compare callback."""
    query = update.callback_query
    await query.answer("Comparing...")
    
    # Parse compare IDs
    ids = query.data.replace("compare_", "").split("_")
    
    text = (
        f"⚖️ *Compare Watches*\n\n"
        f"Comparing listings: {', '.join(ids)}\n\n"
        f"(Side-by-side comparison would be shown here)"
    )
    
    await query.edit_message_text(text, parse_mode="Markdown")

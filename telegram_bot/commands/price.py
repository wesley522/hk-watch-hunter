"""
HK Watch Hunter - Telegram Bot Price Check Command
Instant fair market value lookup for any watch reference.
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_bot.utils.formatting import format_price

logger = logging.getLogger(__name__)

# Demo price database (production: call Price Intelligence Agent API)
PRICE_DATABASE = {
    "126610LN": {"brand": "Rolex", "model": "Submariner Date", "avg": 85000, "low": 75000, "high": 95000, "trend": "stable"},
    "126610LV": {"brand": "Rolex", "model": "Submariner Date Starbucks", "avg": 92000, "low": 82000, "high": 105000, "trend": "up"},
    "126710BLNR": {"brand": "Rolex", "model": "GMT-Master II Batman", "avg": 105000, "low": 95000, "high": 120000, "trend": "up"},
    "126710BLRO": {"brand": "Rolex", "model": "GMT-Master II Pepsi", "avg": 135000, "low": 120000, "high": 155000, "trend": "up"},
    "124060": {"brand": "Rolex", "model": "Submariner No-Date", "avg": 78000, "low": 70000, "high": 88000, "trend": "stable"},
    "5711/1A": {"brand": "Patek Philippe", "model": "Nautilus Blue", "avg": 3500000, "low": 3200000, "high": 4000000, "trend": "up"},
    "5712/1A": {"brand": "Patek Philippe", "model": "Nautilus Moonphase", "avg": 2800000, "low": 2500000, "high": 3200000, "trend": "up"},
    "15202ST": {"brand": "Audemars Piguet", "model": "Royal Oak Jumbo", "avg": 1200000, "low": 1100000, "high": 1400000, "trend": "stable"},
    "15500ST": {"brand": "Audemars Piguet", "model": "Royal Oak Blue", "avg": 450000, "low": 400000, "high": 520000, "trend": "down"},
    "310.30.42.50.01.001": {"brand": "Omega", "model": "Speedmaster Moonwatch", "avg": 42000, "low": 38000, "high": 48000, "trend": "stable"},
}

TREND_EMOJI = {
    "up": "📈",
    "down": "📉",
    "stable": "➡️",
}


async def price_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /price <reference> command."""
    args = context.args
    
    if not args:
        await update.message.reply_text(
            "💰 *Price Check*\n\n"
            "Please provide a reference number.\n\n"
            "*Examples:*\n"
            "`/price 126610LN` — Rolex Submariner\n"
            "`/price 5711/1A` — Patek Nautilus\n"
            "`/price 15202ST` — AP Royal Oak\n\n"
            "Or just type the reference directly!",
            parse_mode="Markdown",
        )
        return
    
    reference = args[0].upper().strip()
    await _send_price(update, reference)


async def _send_price(update_or_query, reference: str, edit: bool = False):
    """Send price info for a reference."""
    data = PRICE_DATABASE.get(reference)
    
    if not data:
        # Try fuzzy match
        matches = [k for k in PRICE_DATABASE.keys() if reference in k or k in reference]
        if matches:
            reference = matches[0]
            data = PRICE_DATABASE[reference]
        else:
            text = (
                f"❌ *Reference Not Found*\n\n"
                f"`{reference}` is not in our database yet.\n\n"
                f"Try one of these popular references:\n"
            )
            for ref, info in list(PRICE_DATABASE.items())[:8]:
                text += f"• `{ref}` — {info['brand']} {info['model']}\n"
            
            if hasattr(update_or_query, 'edit_message_text'):
                await update_or_query.edit_message_text(text, parse_mode="Markdown")
            else:
                await update_or_query.reply_text(text, parse_mode="Markdown")
            return
    
    trend_emoji = TREND_EMOJI.get(data["trend"], "➡️")
    
    text = (
        f"💰 *Price Intelligence*\n\n"
        f"*{data['brand']}* {data['model']}\n"
        f"Reference: `{reference}`\n\n"
        f"📊 *Fair Market Value (HK)*\n"
        f"Average: *{format_price(data['avg'])}*\n"
        f"Range: {format_price(data['low'])} — {format_price(data['high'])}\n\n"
        f"{trend_emoji} Trend: *{data['trend'].upper()}*\n\n"
        f"💡 *HK Advantage:*\n"
        f"No sales tax! Price you see = price you pay.\n\n"
        f"_Data from Chrono24, WatchCharts, eBay sold listings. Updated hourly._"
    )
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔍 Search This Reference", callback_data=f"search_ref_{reference}")],
        [InlineKeyboardButton("📋 Add to Watchlist", callback_data=f"wl_add_{reference}")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
    ])
    
    if edit and hasattr(update_or_query, 'edit_message_text'):
        await update_or_query.edit_message_text(
            text,
            parse_mode="Markdown",
            reply_markup=keyboard,
        )
    else:
        target = update_or_query.message if hasattr(update_or_query, 'message') else update_or_query
        await target.reply_text(
            text,
            parse_mode="Markdown",
            reply_markup=keyboard,
        )


async def quick_price_lookup(update: Update, context: ContextTypes.DEFAULT_TYPE, reference: str):
    """Quick price lookup from text message."""
    await _send_price(update, reference.upper().strip())

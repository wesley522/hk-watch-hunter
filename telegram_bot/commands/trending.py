"""
HK Watch Hunter - Telegram Bot Trending & Hot Deals Commands
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_bot.utils.formatting import format_price

logger = logging.getLogger(__name__)

# Demo trending data
TRENDING_DATA = [
    {"brand": "Rolex", "reference": "126710BLNR", "model": "GMT-Master II Batman", "price": 105000, "change": "+3.2%", "trend": "up"},
    {"brand": "Patek Philippe", "reference": "5712/1A", "model": "Nautilus Moonphase", "price": 2800000, "change": "+5.8%", "trend": "up"},
    {"brand": "Audemars Piguet", "reference": "15500ST", "model": "Royal Oak Blue", "price": 420000, "change": "-2.1%", "trend": "down"},
    {"brand": "Omega", "reference": "310.30.42.50.01.001", "model": "Speedmaster", "price": 42000, "change": "+0.5%", "trend": "up"},
    {"brand": "Rolex", "reference": "126610LV", "model": "Submariner Starbucks", "price": 92000, "change": "+1.8%", "trend": "up"},
    {"brand": "Cartier", "reference": "WSSA0030", "model": "Santos Large", "price": 58000, "change": "-0.3%", "trend": "stable"},
]

HOT_DEALS_DATA = [
    {"id": 101, "brand": "Rolex", "model": "Submariner Date", "reference": "126610LN", "price_hkd": 75000, "market_price": 85000, "deal_score": -12.5, "source": "chrono24", "condition": "excellent", "location": "Central"},
    {"id": 102, "brand": "Omega", "model": "Speedmaster", "reference": "310.30.42.50.01.001", "price_hkd": 38000, "market_price": 42000, "deal_score": -10.2, "source": "carousell_hk", "condition": "good", "location": "TST"},
    {"id": 103, "brand": "Tudor", "model": "Black Bay 58", "reference": "M79030N", "price_hkd": 22000, "market_price": 26000, "deal_score": -15.8, "source": "wristcheck", "condition": "unworn", "location": "Causeway Bay"},
    {"id": 104, "brand": "IWC", "model": "Pilot's Watch", "reference": "IW377710", "price_hkd": 32000, "market_price": 38000, "deal_score": -15.0, "source": "moonphasewatches", "condition": "excellent", "location": "Wan Chai"},
    {"id": 105, "brand": "Panerai", "model": "Luminor Marina", "reference": "PAM01312", "price_hkd": 48000, "market_price": 55000, "deal_score": -12.7, "source": "chrono24", "condition": "mint", "location": "Central"},
]

TREND_EMOJI = {
    "up": "📈",
    "down": "📉",
    "stable": "➡️",
}


async def trending_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /trending command."""
    text = "📈 *Market Trends*\n\n"
    text += "7-day price movement for popular references:\n\n"
    
    for item in TRENDING_DATA:
        emoji = TREND_EMOJI.get(item["trend"], "➡️")
        text += (
            f"{emoji} *{item['brand']}* {item['model']}\n"
            f"   `{item['reference']}`\n"
            f"   {format_price(item['price'])} | {item['change']}\n\n"
        )
    
    text += (
        "\n💡 *Tip:* Prices in HK often trade above global average due to\n"
        "zero sales tax and strong local demand. Use our deal scoring\n"
        "to find the best opportunities."
    )
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔥 See Hot Deals", callback_data="menu_hotdeals")],
        [InlineKeyboardButton("🔍 Search Watches", callback_data="menu_search")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
    ])
    
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=keyboard,
    )


async def hot_deals_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /hotdeals command."""
    text = "🔥 *Hot Deals — Below Market Value*\n\n"
    text += "These listings are significantly below fair market value:\n\n"
    
    for i, deal in enumerate(HOT_DEALS_DATA, 1):
        savings = deal["market_price"] - deal["price_hkd"]
        text += (
            f"{i}. *{deal['brand']}* {deal['model']}\n"
            f"   Ref: `{deal['reference']}`\n"
            f"   💰 *{format_price(deal['price_hkd'])}*"
            f"   (save {format_price(savings)})\n"
            f"   📉 {abs(deal['deal_score'])}% below market\n"
            f"   📍 {deal['location']} | {deal['condition']}\n"
            f"   Source: {deal['source']}\n\n"
        )
    
    text += (
        "⚠️ *Important:* Always verify sellers and inspect watches in person.\n"
        "Hot deals move fast — contact sellers immediately!"
    )
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔍 Search All Deals", callback_data="menu_search")],
        [InlineKeyboardButton("📋 Save to Watchlist", callback_data="menu_watchlist")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
    ])
    
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=keyboard,
    )

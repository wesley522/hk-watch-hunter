"""
HK Watch Hunter - Telegram Bot /start and /help commands
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_bot.bot.config import config


WELCOME_MESSAGE = """
🇭🇰 *Welcome to HK Watch Hunter!*

The ultimate watch discovery platform for Hong Kong. I aggregate inventory from 25+ sources including Chrono24, WristCheck, Carousell, local dealers, and auction houses — with real-time price intelligence.

*Key Features:*
🔍 *Search* — Find watches by brand, model, reference, price, district
💰 *Price Check* — Instant fair market value for any reference
🔥 *Hot Deals* — Below-market opportunities flagged automatically
📋 *Watchlist* — Save watches and get price drop alerts
🔔 *Alerts* — Get notified when new listings match your criteria
🏪 *Dealers* — Find verified dealers near you
📈 *Trending* — See what's hot in the HK market

*Hong Kong Advantage:*
✅ *0% Sales Tax* — No VAT, no GST, no sales tax
✅ *FPS / PayMe* — Instant local payments
✅ *Meet in Person* — Filter for face-to-face deals

*Quick Start:*
Type any watch reference like `126610LN` or brand like `Rolex Submariner`
Or use the buttons below 👇
"""

HELP_MESSAGE = """
📖 *HK Watch Hunter Commands*

*/start* — Welcome message and quick menu
*/search* — Advanced search with filters
*/price <reference>* — Check fair market value
  Example: `/price 126610LN`
*/watchlist* — View your saved watches
*/alerts* — Manage your alert subscriptions
*/trending* — See trending watches
*/hotdeals* — Current best deals
*/dealers* — Find dealers by district
*/help* — Show this message

*Quick Searches (just type):*
• `Rolex under 100k` — Brand + price
• `126610LN` — Reference number
• `Patek Nautilus` — Brand + model
• `unworn Omega` — Condition + brand

*Tips:*
• All prices shown in HKD (USD in brackets)
• 🔥 = Hot deal (12%+ below market)
• 👍 = Good deal (8%+ below market)
• 🛡️ = Licensed second-hand dealer
• ✓ = Verified seller
"""


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    keyboard = [
        [
            InlineKeyboardButton("🔍 Search", callback_data="menu_search"),
            InlineKeyboardButton("🔥 Hot Deals", callback_data="menu_hotdeals"),
        ],
        [
            InlineKeyboardButton("💰 Price Check", callback_data="menu_price"),
            InlineKeyboardButton("📈 Trending", callback_data="menu_trending"),
        ],
        [
            InlineKeyboardButton("📋 My Watchlist", callback_data="menu_watchlist"),
            InlineKeyboardButton("🔔 My Alerts", callback_data="menu_alerts"),
        ],
        [
            InlineKeyboardButton("🏪 Find Dealers", callback_data="menu_dealers"),
            InlineKeyboardButton("❓ Help", callback_data="menu_help"),
        ],
    ]
    
    await update.message.reply_text(
        WELCOME_MESSAGE,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
        disable_web_page_preview=True,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    await update.message.reply_text(
        HELP_MESSAGE,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )

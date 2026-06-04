"""
HK Watch Hunter - Telegram Bot Alert Commands
Subscribe to deal alerts, price drops, and rare piece notifications.
"""

import logging
from typing import Dict, List

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler

from telegram_bot.bot.config import config
from telegram_bot.utils.formatting import format_price

logger = logging.getLogger(__name__)

# Conversation states
ALERT_BRAND, ALERT_MAX_PRICE, ALERT_CONDITION = range(3)

# In-memory alerts (use database in production)
user_alerts: Dict[int, List[dict]] = {}


async def alerts_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /alerts command."""
    user_id = update.effective_user.id
    alerts = user_alerts.get(user_id, [])
    
    if not alerts:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("➕ Create New Alert", callback_data="alert_new")],
            [InlineKeyboardButton("🔥 Subscribe to Hot Deals", callback_data="alert_hotdeals")],
            [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
        ])
        
        await update.message.reply_text(
            "🔔 *Your Alerts*\n\n"
            "You have no active alerts.\n\n"
            "Set up alerts and I'll notify you when:\n"
            "• New listings match your criteria\n"
            "• Prices drop on watched items\n"
            "• Rare pieces appear\n"
            "• Deals go 10%+ below market value\n\n"
            "Alerts are sent via Telegram instantly!",
            parse_mode="Markdown",
            reply_markup=keyboard,
        )
        return
    
    text = f"🔔 *Your Alerts* ({len(alerts)} active)\n\n"
    
    for i, alert in enumerate(alerts, 1):
        status = "✅" if alert.get("active", True) else "⏸️"
        text += (
            f"{i}. {status} *{alert.get('name', 'Unnamed')}*\n"
            f"   Brand: {alert.get('brand', 'Any')}\n"
            f"   Max Price: {format_price(alert.get('max_price_hkd', 0))}\n"
            f"   Condition: {alert.get('condition', 'Any')}\n\n"
        )
    
    keyboard_rows = []
    for alert in alerts:
        alert_id = alert.get("id", 0)
        keyboard_rows.append([
            InlineKeyboardButton(
                f"{'⏸️' if alert.get('active') else '▶️'} Toggle",
                callback_data=f"alert_toggle_{alert_id}"
            ),
            InlineKeyboardButton(
                "🗑️ Delete",
                callback_data=f"alert_del_{alert_id}"
            ),
        ])
    
    keyboard_rows.append([
        InlineKeyboardButton("➕ New Alert", callback_data="alert_new"),
        InlineKeyboardButton("🏠 Menu", callback_data="menu_start"),
    ])
    
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard_rows),
    )


async def alert_create_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start creating a new alert."""
    query = update.callback_query
    await query.answer()
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(b, callback_data=f"alert_brand_{b}")]
        for b in config.POPULAR_BRANDS[:10]
    ] + [
        [InlineKeyboardButton("Any Brand", callback_data="alert_brand_any")],
        [InlineKeyboardButton("❌ Cancel", callback_data="menu_start")],
    ])
    
    await query.edit_message_text(
        "🔔 *Create Alert*\n\n"
        "*Step 1: Choose Brand*\n\n"
        "I'll monitor all sources and notify you instantly when a matching watch appears.",
        parse_mode="Markdown",
        reply_markup=keyboard,
    )
    
    return ALERT_BRAND


async def alert_delete_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete an alert."""
    query = update.callback_query
    await query.answer("🗑️ Alert deleted")
    
    user_id = update.effective_user.id
    alert_id = int(query.data.replace("alert_del_", ""))
    
    if user_id in user_alerts:
        user_alerts[user_id] = [
            a for a in user_alerts[user_id] if a.get("id") != alert_id
        ]
    
    # Refresh alerts view
    await alerts_command(update, context)


async def alert_toggle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Toggle alert on/off."""
    query = update.callback_query
    await query.answer("Toggled")
    
    user_id = update.effective_user.id
    alert_id = int(query.data.replace("alert_toggle_", ""))
    
    if user_id in user_alerts:
        for alert in user_alerts[user_id]:
            if alert.get("id") == alert_id:
                alert["active"] = not alert.get("active", True)
                break
    
    await alerts_command(update, context)

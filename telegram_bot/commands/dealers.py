"""
HK Watch Hunter - Telegram Bot Dealer Commands
Find verified watch dealers in Hong Kong by district.
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_bot.bot.config import config

logger = logging.getLogger(__name__)

# Demo dealer database
DEALERS_DB = [
    {"id": 1, "name": "The Hour Glass", "type": "authorized_dealer", "district": "Central", "address": "Prince's Building, Central", "brands": ["Patek Philippe", "Rolex", "Audemars Piguet", "Omega"], "verified": True, "licensed": True, "phone": "+852 2523 6623", "rating": 4.8, "reviews": 120},
    {"id": 2, "name": "Moon Phase Watches", "type": "pre_owned_dealer", "district": "Central", "address": "48 Queen's Road Central", "brands": ["Rolex", "Patek Philippe", "Audemars Piguet"], "verified": True, "licensed": True, "phone": "+852 2526 8888", "rating": 4.6, "reviews": 85},
    {"id": 3, "name": "WristCheck", "type": "marketplace", "district": "Central", "address": "Online + Central Showroom", "brands": ["Rolex", "Patek Philippe", "Audemars Piguet", "Omega", "Cartier"], "verified": True, "licensed": False, "phone": "+852 3891 8888", "rating": 4.7, "reviews": 200},
    {"id": 4, "name": "Ken Watches", "type": "pre_owned_dealer", "district": "TST", "address": "17 Carnarvon Road, Tsim Sha Tsui", "brands": ["Rolex", "Patek Philippe", "Omega"], "verified": True, "licensed": True, "phone": "+852 2366 7788", "rating": 4.5, "reviews": 60},
    {"id": 5, "name": "The 1916 Company", "type": "pre_owned_dealer", "district": "Central", "address": "8 Wyndham Street, Central", "brands": ["Rolex", "Patek Philippe", "Audemars Piguet"], "verified": True, "licensed": True, "phone": "+852 2810 6666", "rating": 4.9, "reviews": 45},
    {"id": 6, "name": "WatchBox Hong Kong", "type": "pre_owned_dealer", "district": "Central", "address": "Landmark, Central", "brands": ["Rolex", "Patek Philippe", "Audemars Piguet", "Cartier", "Omega"], "verified": True, "licensed": True, "phone": "+852 3952 8800", "rating": 4.7, "reviews": 150},
    {"id": 7, "name": "Watches of Switzerland", "type": "authorized_dealer", "district": "Central", "address": "IFC Mall, Central", "brands": ["Rolex", "Omega", "Tudor", "Breitling"], "verified": True, "licensed": True, "phone": "+852 2234 7700", "rating": 4.6, "reviews": 95},
]


async def dealers_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /dealers command."""
    text = (
        "🏪 *Watch Dealers in Hong Kong*\n\n"
        "Select a district to find dealers near you:\n\n"
        "All listed dealers are verified. 🛡️ = Licensed (Cap. 615)\n"
    )
    
    # Build district buttons
    districts = sorted(set(d["district"] for d in DEALERS_DB))
    keyboard_rows = []
    for district in districts:
        count = sum(1 for d in DEALERS_DB if d["district"] == district)
        keyboard_rows.append([
            InlineKeyboardButton(
                f"📍 {district} ({count})",
                callback_data=f"dealer_district_{district}"
            )
        ])
    
    keyboard_rows.append([
        InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start"),
    ])
    
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard_rows),
    )


async def dealer_detail_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle dealer selection."""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data.startswith("dealer_district_"):
        district = data.replace("dealer_district_", "")
        dealers = [d for d in DEALERS_DB if d["district"] == district]
        
        text = f"🏪 *Dealers in {district}*\n\n"
        
        for dealer in dealers:
            licensed = "🛡️" if dealer["licensed"] else ""
            verified = "✓" if dealer["verified"] else ""
            text += (
                f"*{dealer['name']}* {licensed} {verified}\n"
                f"📍 {dealer['address']}\n"
                f"📞 {dealer['phone']}\n"
                f"⭐ {dealer['rating']} ({dealer['reviews']} reviews)\n"
                f"Brands: {', '.join(dealer['brands'][:4])}\n\n"
            )
        
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Back to Districts", callback_data="menu_dealers")],
            [InlineKeyboardButton("🔍 Search Their Inventory", callback_data=f"dealer_search_{dealers[0]['id']}")],
            [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
        ])
        
        await query.edit_message_text(
            text,
            parse_mode="Markdown",
            reply_markup=keyboard,
        )
    
    elif data.startswith("dealer_search_"):
        dealer_id = int(data.replace("dealer_search_", ""))
        dealer = next((d for d in DEALERS_DB if d["id"] == dealer_id), None)
        
        if dealer:
            await query.edit_message_text(
                f"🔍 Searching inventory for *{dealer['name']}*...\n\n"
                f"(This would show their current stock from the API)",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🏠 Main Menu", callback_data="menu_start")],
                ]),
            )

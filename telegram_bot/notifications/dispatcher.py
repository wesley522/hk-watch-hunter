"""
HK Watch Hunter - Telegram Bot Notification Dispatcher
Sends real-time alerts to users via Telegram.
"""

import asyncio
import logging
from datetime import datetime
from typing import List, Dict

from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup

from telegram_bot.bot.config import config
from telegram_bot.utils.formatting import format_price, format_listing_card

logger = logging.getLogger(__name__)


class NotificationDispatcher:
    """
    Dispatches watch alerts to Telegram users.
    Runs as a background task checking for triggers periodically.
    """
    
    def __init__(self, bot: Bot):
        self.bot = bot
        self.running = False
        self.task = None
    
    async def start(self):
        """Start the notification dispatcher."""
        self.running = True
        self.task = asyncio.create_task(self._alert_loop())
        logger.info("🔔 Notification dispatcher started")
    
    async def stop(self):
        """Stop the notification dispatcher."""
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("🔔 Notification dispatcher stopped")
    
    async def _alert_loop(self):
        """Main alert checking loop."""
        while self.running:
            try:
                await self._check_and_send_alerts()
            except Exception as e:
                logger.error(f"Alert loop error: {e}")
            
            await asyncio.sleep(config.CHECK_ALERTS_INTERVAL_SEC)
    
    async def _check_and_send_alerts(self):
        """Check for alert triggers and send notifications."""
        # In production:
        # 1. Query database for new listings since last check
        # 2. Match against user alert criteria
        # 3. Send Telegram messages
        
        logger.debug("Checking for alerts...")
        # Placeholder — would integrate with Alert Agent
    
    async def send_price_drop_alert(
        self,
        chat_id: int,
        listing: dict,
        old_price: int,
        new_price: int,
    ):
        """Send a price drop alert."""
        drop_pct = ((old_price - new_price) / old_price) * 100
        savings = old_price - new_price
        
        text = (
            f"📉 *PRICE DROP ALERT*\n\n"
            f"*{listing.get('brand')}* {listing.get('model', '')}\n"
            f"Ref: `{listing.get('reference', 'N/A')}`\n\n"
            f"💰 *Old Price:* ~~{format_price(old_price)}~~\n"
            f"💰 *New Price:* *{format_price(new_price)}*\n"
            f"📉 *Drop:* {drop_pct:.1f}% ({format_price(savings)} saved)\n\n"
            f"Source: {listing.get('source', 'Unknown')}\n"
            f"Condition: {listing.get('condition', 'N/A')}\n"
        )
        
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🔗 View Listing", url=listing.get("listing_url", "#")),
            ],
            [
                InlineKeyboardButton("📋 Add to Watchlist", callback_data=f"wl_add_{listing.get('id')}"),
                InlineKeyboardButton("🏠 Menu", callback_data="menu_start"),
            ],
        ])
        
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="Markdown",
                reply_markup=keyboard,
                disable_web_page_preview=True,
            )
            logger.info(f"Sent price drop alert to {chat_id}")
        except Exception as e:
            logger.error(f"Failed to send alert to {chat_id}: {e}")
    
    async def send_new_listing_alert(
        self,
        chat_id: int,
        listing: dict,
        search_name: str,
    ):
        """Send a new listing matching saved search."""
        deal_label = listing.get("deal_label", "")
        deal_emoji = "🔥" if deal_label == "hot_deal" else "👍" if deal_label == "good_deal" else "📌"
        
        text = (
            f"🆕 *NEW LISTING MATCHES YOUR SEARCH*\n"
            f"Search: *{search_name}*\n\n"
            f"{deal_emoji} *{listing.get('brand')}* {listing.get('model', '')}\n"
            f"Ref: `{listing.get('reference', 'N/A')}`\n"
            f"💰 {format_price(listing.get('price_hkd'))}\n"
            f"📍 {listing.get('location_district', 'HK')}\n"
            f"Source: {listing.get('source', 'Unknown')}\n"
        )
        
        if listing.get("deal_score"):
            text += f"📉 {abs(listing['deal_score'])}% below market\n"
        
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🔗 View Listing", url=listing.get("listing_url", "#")),
            ],
            [
                InlineKeyboardButton("📋 Save", callback_data=f"wl_add_{listing.get('id')}"),
                InlineKeyboardButton("🏠 Menu", callback_data="menu_start"),
            ],
        ])
        
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="Markdown",
                reply_markup=keyboard,
                disable_web_page_preview=True,
            )
            logger.info(f"Sent new listing alert to {chat_id}")
        except Exception as e:
            logger.error(f"Failed to send alert to {chat_id}: {e}")
    
    async def send_rare_piece_alert(
        self,
        chat_id: int,
        listing: dict,
    ):
        """Send a rare piece alert."""
        text = (
            f"💎 *RARE PIECE ALERT*\n\n"
            f"*{listing.get('brand')}* {listing.get('model', '')}\n"
            f"Ref: `{listing.get('reference', 'N/A')}`\n\n"
            f"💰 {format_price(listing.get('price_hkd'))}\n"
            f"📍 {listing.get('location_district', 'HK')}\n"
            f"Source: {listing.get('source', 'Unknown')}\n\n"
            f"⚠️ Rare pieces move fast. Contact the seller immediately!"
        )
        
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🔗 View Now", url=listing.get("listing_url", "#")),
                InlineKeyboardButton("📋 Save", callback_data=f"wl_add_{listing.get('id')}"),
            ],
        ])
        
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="Markdown",
                reply_markup=keyboard,
                disable_web_page_preview=True,
            )
            logger.info(f"Sent rare piece alert to {chat_id}")
        except Exception as e:
            logger.error(f"Failed to send alert to {chat_id}: {e}")
    
    async def send_below_market_alert(
        self,
        chat_id: int,
        listing: dict,
    ):
        """Send a below-market deal alert."""
        deal_score = listing.get("deal_score", 0)
        fmv = listing.get("fair_market_value_hkd", 0)
        price = listing.get("price_hkd", 0)
        savings = fmv - price if fmv and price else 0
        
        text = (
            f"🔥 *DEAL ALERT — BELOW MARKET*\n\n"
            f"*{listing.get('brand')}* {listing.get('model', '')}\n"
            f"Ref: `{listing.get('reference', 'N/A')}`\n\n"
            f"💰 Listed: *{format_price(price)}*\n"
            f"📊 Market Value: {format_price(fmv)}\n"
            f"💵 Savings: *{format_price(savings)}*\n"
            f"📉 {abs(deal_score):.1f}% below market\n\n"
            f"📍 {listing.get('location_district', 'HK')}\n"
            f"Source: {listing.get('source', 'Unknown')}\n\n"
            f"⏰ Act fast — deals like this don't last!"
        )
        
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🔗 View Listing", url=listing.get("listing_url", "#")),
            ],
            [
                InlineKeyboardButton("📋 Save to Watchlist", callback_data=f"wl_add_{listing.get('id')}"),
                InlineKeyboardButton("🏠 Menu", callback_data="menu_start"),
            ],
        ])
        
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="Markdown",
                reply_markup=keyboard,
                disable_web_page_preview=True,
            )
            logger.info(f"Sent below-market alert to {chat_id}")
        except Exception as e:
            logger.error(f"Failed to send alert to {chat_id}: {e}")
    
    async def broadcast_hot_deals(self, chat_ids: List[int], deals: List[dict]):
        """Broadcast daily hot deals digest."""
        if not deals:
            return
        
        text = "🔥 *Daily Hot Deals Digest*\n\n"
        for i, deal in enumerate(deals[:5], 1):
            text += (
                f"{i}. *{deal.get('brand')}* {deal.get('model', '')}\n"
                f"   `{deal.get('reference', 'N/A')}`\n"
                f"   💰 {format_price(deal.get('price_hkd'))}\n"
                f"   📉 {abs(deal.get('deal_score', 0)):.1f}% below market\n\n"
            )
        
        for chat_id in chat_ids:
            try:
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=text,
                    parse_mode="Markdown",
                    disable_web_page_preview=True,
                )
            except Exception as e:
                logger.error(f"Failed to broadcast to {chat_id}: {e}")

"""
HK Watch Hunter - Telegram Bot Application
Main bot setup with command handlers, callback queries, and polling.
"""

import logging
import asyncio
from typing import Optional

from telegram import Update
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    filters,
    ContextTypes,
)

from telegram_bot.bot.config import config
from telegram_bot.commands.start import start_command, help_command
from telegram_bot.commands.search import (
    search_command,
    search_brand_callback,
    search_price_callback,
    search_condition_callback,
    search_execute,
    search_pagination,
    SEARCH_BRAND, SEARCH_PRICE, SEARCH_CONDITION,
)
from telegram_bot.commands.price import price_command
from telegram_bot.commands.watchlist import (
    watchlist_command,
    watchlist_add_callback,
    watchlist_remove_callback,
    watchlist_clear,
)
from telegram_bot.commands.alerts import (
    alerts_command,
    alert_create_callback,
    alert_delete_callback,
    alert_toggle,
    ALERT_BRAND, ALERT_MAX_PRICE, ALERT_CONDITION,
)
from telegram_bot.commands.trending import trending_command, hot_deals_command
from telegram_bot.commands.dealers import dealers_command, dealer_detail_callback
from telegram_bot.handlers.callbacks import (
    handle_callback,
    handle_listing_detail,
    handle_compare,
)
from telegram_bot.handlers.messages import handle_text_message
from telegram_bot.notifications.dispatcher import NotificationDispatcher

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


class HKWatchHunterBot:
    """Main Telegram bot for HK Watch Hunter."""
    
    def __init__(self):
        if not config.BOT_TOKEN:
            raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required!")
        
        self.app: Optional[Application] = None
        self.dispatcher: Optional[NotificationDispatcher] = None
    
    def build_app(self) -> Application:
        """Build and configure the bot application."""
        builder = ApplicationBuilder().token(config.BOT_TOKEN)
        
        if config.USE_WEBHOOK:
            builder = builder.read_timeout(30).write_timeout(30)
        
        application = builder.build()
        self.app = application
        
        # Register handlers
        self._register_commands(application)
        self._register_conversations(application)
        self._register_callbacks(application)
        self._register_messages(application)
        
        return application
    
    def _register_commands(self, app: Application):
        """Register command handlers."""
        commands = [
            ("start", start_command),
            ("help", help_command),
            ("search", search_command),
            ("price", price_command),
            ("watchlist", watchlist_command),
            ("alerts", alerts_command),
            ("trending", trending_command),
            ("hotdeals", hot_deals_command),
            ("dealers", dealers_command),
        ]
        
        for cmd, handler in commands:
            app.add_handler(CommandHandler(cmd, handler))
            logger.info(f"Registered command: /{cmd}")
    
    def _register_conversations(self, app: Application):
        """Register conversation handlers for multi-step flows."""
        
        # Search conversation
        search_conv = ConversationHandler(
            entry_points=[CommandHandler("search", search_command)],
            states={
                SEARCH_BRAND: [
                    CallbackQueryHandler(search_brand_callback, pattern=r"^search_brand_"),
                ],
                SEARCH_PRICE: [
                    CallbackQueryHandler(search_price_callback, pattern=r"^search_price_"),
                ],
                SEARCH_CONDITION: [
                    CallbackQueryHandler(search_condition_callback, pattern=r"^search_cond_"),
                    CallbackQueryHandler(search_execute, pattern=r"^search_go$"),
                ],
            },
            fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
            per_message=False,
        )
        app.add_handler(search_conv)
        
        # Alert creation conversation
        alert_conv = ConversationHandler(
            entry_points=[CallbackQueryHandler(alert_create_callback, pattern=r"^alert_new$")],
            states={
                ALERT_BRAND: [
                    CallbackQueryHandler(lambda u, c: c, pattern=r"^alert_brand_"),
                ],
                ALERT_MAX_PRICE: [
                    CallbackQueryHandler(lambda u, c: c, pattern=r"^alert_price_"),
                ],
                ALERT_CONDITION: [
                    CallbackQueryHandler(lambda u, c: c, pattern=r"^alert_cond_"),
                ],
            },
            fallbacks=[CommandHandler("cancel", lambda u, c: ConversationHandler.END)],
            per_message=False,
        )
        app.add_handler(alert_conv)
    
    def _register_callbacks(self, app: Application):
        """Register callback query handlers."""
        # Pagination
        app.add_handler(CallbackQueryHandler(search_pagination, pattern=r"^page_"))
        
        # Listing detail
        app.add_handler(CallbackQueryHandler(handle_listing_detail, pattern=r"^listing_"))
        
        # Watchlist actions
        app.add_handler(CallbackQueryHandler(watchlist_add_callback, pattern=r"^wl_add_"))
        app.add_handler(CallbackQueryHandler(watchlist_remove_callback, pattern=r"^wl_remove_"))
        app.add_handler(CallbackQueryHandler(watchlist_clear, pattern=r"^wl_clear$"))
        
        # Alert actions
        app.add_handler(CallbackQueryHandler(alert_delete_callback, pattern=r"^alert_del_"))
        app.add_handler(CallbackQueryHandler(alert_toggle, pattern=r"^alert_toggle_"))
        
        # Dealer actions
        app.add_handler(CallbackQueryHandler(dealer_detail_callback, pattern=r"^dealer_"))
        
        # Compare
        app.add_handler(CallbackQueryHandler(handle_compare, pattern=r"^compare_"))
        
        # Generic catch-all
        app.add_handler(CallbackQueryHandler(handle_callback))
    
    def _register_messages(self, app: Application):
        """Register message handlers."""
        # Handle text messages (quick search, price queries)
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    
    async def setup_notifications(self):
        """Set up the notification dispatcher."""
        self.dispatcher = NotificationDispatcher(self.app.bot)
        await self.dispatcher.start()
    
    async def run_polling(self):
        """Run bot in polling mode."""
        app = self.build_app()
        
        if config.ENABLE_ALERTS:
            await self.setup_notifications()
        
        logger.info("🤖 Starting HK Watch Hunter Telegram Bot (polling mode)...")
        await app.initialize()
        await app.start()
        await app.updater.start_polling(drop_pending_updates=True)
        
        logger.info("✅ Bot is running. Press Ctrl+C to stop.")
        
        # Keep running
        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            pass
        finally:
            await app.updater.stop()
            await app.stop()
            await app.shutdown()
    
    async def run_webhook(self):
        """Run bot in webhook mode."""
        app = self.build_app()
        
        if config.ENABLE_ALERTS:
            await self.setup_notifications()
        
        logger.info(f"🤖 Starting HK Watch Hunter Telegram Bot (webhook mode)...")
        logger.info(f"   Webhook URL: {config.WEBHOOK_URL}")
        
        await app.initialize()
        await app.start()
        await app.updater.start_webhook(
            listen="0.0.0.0",
            port=config.WEBHOOK_PORT,
            webhook_url=config.WEBHOOK_URL,
        )
    
    def run(self):
        """Main entry point."""
        if config.USE_WEBHOOK:
            asyncio.run(self.run_webhook())
        else:
            asyncio.run(self.run_polling())


def main():
    bot = HKWatchHunterBot()
    bot.run()


if __name__ == "__main__":
    main()

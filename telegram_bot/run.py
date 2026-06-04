#!/usr/bin/env python3
"""
HK Watch Hunter - Telegram Bot Runner
Simple entry point to start the bot.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from telegram_bot.bot.bot_app import main

if __name__ == "__main__":
    main()

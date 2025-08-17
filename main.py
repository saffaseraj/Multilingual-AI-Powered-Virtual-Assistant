# =====================================================================
# Project: Multilingual Telegram AI Bot
# Author: Saffa SERAJ
# Description: This file is part of the Multilingual-Telegram-AI-Bot project,
#              a scalable, multilingual customer care bot integrated with Telegram.
#              Provides 24/7 support with text, voice, and AI-powered NLP.
# Date: 2024-11-24
# =====================================================================

from telegram.ext import CommandHandler
from core.appLogger import setup_combined_logger, configure_root_logger, sys_logger
from core.bot_manager import BotManager

# =====================================================================
# Main entry point for the Multilingual Telegram AI Bot.
# Sets up logging, initializes the BotManager, and starts the bot.
# =====================================================================
def main():
    """Initialize and run the bot."""
    #setup_combined_logger()  # Setup logging immediately
    configure_root_logger()
    sys_logger.info("Starting the Multilingual Telegram AI Bot...")

    try:
        bot_manager = BotManager()
        bot_manager.run()
    except KeyboardInterrupt:
        sys_logger.warning("Shutdown signal received. Stopping the bot gracefully...")
    except Exception as e:
        sys_logger.error(f"An unexpected error occurred: {e}", exc_info=True)


if __name__ == "__main__":
    main()
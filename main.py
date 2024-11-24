# =====================================================================
# Project: Multilingual Telegram AI Bot
# Author: Saffa SERAJ
# Description: This file is part of the Multilingual-Telegram-AI-Bot project,
#              a scalable, multilingual customer care bot integrated with Telegram.
#              Provides 24/7 support with text, voice, and AI-powered NLP.
# Date: 2024-11-24
# =====================================================================

"""
Main entry point for the Multilingual-Telegram-AI-Bot.

This script initializes the bot, sets up logging, and handles unexpected errors gracefully.
"""

import logging
from core.bot_manager import BotManager

# Set up detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)

def main():
    """
    Initializes and runs the bot.
    Handles errors gracefully and logs important events.
    """
    logging.info("Starting the Multilingual Telegram AI Bot...")
    
    try:
        # Instantiate the bot manager
        bot_manager = BotManager()
        
        # Log that the bot is starting
        logging.info("BotManager instance created successfully. Running the bot...")
        
        # Run the bot
        bot_manager.run()
    
    except KeyboardInterrupt:
        logging.warning("Shutdown signal received. Stopping the bot gracefully...")
    
    except Exception as e:
        # Log the error in detail and suggest checking configurations or logs
        logging.error(f"An unexpected error occurred: {e}", exc_info=True)
        print("An unexpected error occurred. Please check the logs for more details.")

if __name__ == "__main__":
    main()

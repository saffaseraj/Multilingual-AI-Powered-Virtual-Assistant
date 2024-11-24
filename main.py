import logging
from core.bot_manager import BotManager

# Set up detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)

# Instantiate the bot and handle potential errors
try:
    bot_manager = BotManager()
    bot_manager.run()
except Exception as e:
    logging.error(f"An unexpected error occurred: {e}", exc_info=True)
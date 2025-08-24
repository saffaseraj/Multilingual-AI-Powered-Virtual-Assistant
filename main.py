# =====================================================================
# Project: Multilingual AI Assistant
# Author: Saffa SERAJ
# Description: Main entry point for the application.
#              Initializes all components and starts the selected interface.
# Date: 2024-11-25
# =====================================================================

# Add src to the Python path to allow for absolute imports
import sys
import os
from configparser import ConfigParser

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, PROJECT_ROOT)

from src.shared.app_logger import configure_root_logger, sys_logger
from src.core.language_manager import LanguageManager
from src.core.knowledge_base import KnowledgeBase
from src.core.local_llm import LocalLLM
from src.core.assistant import VirtualAssistant
from src.interfaces.telegram_interface import TelegramInterface

def main():
    """
    Initializes and runs the entire AI Assistant application.

    This function follows these steps:
    1. Sets up global logging.
    2. Initializes all core AI components (LanguageManager, KnowledgeBase, LocalLLM).
    3. Injects these components into the main VirtualAssistant instance.
    4. Initializes the desired user interface (e.g., TelegramInterface).
    5. Injects the VirtualAssistant into the interface.
    6. Runs the interface to start the application.
    """
    # 1. Setup Logging
    configure_root_logger()
    sys_logger.info("Application starting...")
    try:
        # 2. Initialize Core Components
        # Load config to be passed to components
        config = ConfigParser()
        config.read("config/bot.conf")

        sys_logger.info("Initializing core components...")
        # Pass the config object to LanguageManager
        language_manager = LanguageManager(config=config) #Configurable in Conf
        knowledge_base = KnowledgeBase(db_path="./data/vector_db")
        #local_llm = LocalLLM(model_name="microsoft/DialoGPT-medium")
        #local_llm = LocalLLM(model_name="bigscience/bloomz-560m") # <-- Model upgraded to have a better support of Persian and Multilanguage
        local_llm = LocalLLM()
        sys_logger.info("Core components initialized.")

        # 3. Initialize the Virtual Assistant (The Brain)
        assistant = VirtualAssistant(
            language_manager=language_manager,
            llm=local_llm,
            kb=knowledge_base
        )

        # 4. Initialize and Run the User Interface (The Body)
        # In the future, you could have a config flag to choose which interface to run.
        sys_logger.info("Initializing Telegram Interface...")
        # Pass the config object to TelegramInterface as well
        telegram_bot = TelegramInterface(assistant=assistant, config=config)
        # 5. Start the bot
        telegram_bot.run()
    except Exception as e:
        sys_logger.critical(f"A fatal error occurred during application startup: {e}", exc_info=True)
    finally:
        sys_logger.info("Application shutting down.")

if __name__ == "__main__":
    main()

# =====================================================================
# Project: Multilingual Telegram AI Bot
# Author: Saffa SERAJ
# Description: This file is part of the Multilingual-Telegram-AI-Bot project,
#              a scalable, multilingual customer care bot integrated with Telegram.
#              Provides 24/7 support with text, voice, and AI-powered NLP.
# Date: 2024-11-24
# =====================================================================

"""Handles Telegram Bot operations including message handling and workflow orchestration."""
from telegram import Update
from telegram.ext import ApplicationBuilder, Application, CommandHandler, MessageHandler, filters, CallbackContext
from configparser import ConfigParser  # Ensure ConfigParser is imported
from core.utils import get_botfather_token  # Correct import for get_botfather_token
from core.language_manager import LanguageManager  # Correct import for LanguageManager
import logging

logging.basicConfig(level=logging.INFO)

"""Initialize the BotManager and load configurations."""
class BotManager:
    def __init__(self):
        config = ConfigParser()  # Initialize ConfigParser
        config.read("config/bot.conf")  # Read bot.conf
        self.token = get_botfather_token(config)  # Retrieve token using get_botfather_token
        self.application = ApplicationBuilder().token(self.token).build()  # Build the Telegram bot application
        self.language_manager = LanguageManager()

        # Register command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text))
        self.application.add_handler(MessageHandler(filters.VOICE, self.handle_voice))

    def run(self):
        # Log bot starting
        logging.info("Initializing BotManager with configurations.")
        """Run the bot application."""
        self.application.run_polling()

    async def start_command(self, update: Update, context: CallbackContext):
        """Handle the /start command and send the greeting and default messages."""
        default_language = "fa"  # Default to Persian
        greeting = self.language_manager.get_greeting_message(default_language)
        default_response = self.language_manager.get_response("responses.default", default_language)
        await update.message.reply_text(greeting + "\n" + default_response)

    async def handle_text(self, update: Update, context: CallbackContext):
        """Handle text messages."""
        user_text = update.message.text
        detected_language = await self.language_manager.detect_language(user_text)
        greeting = self.language_manager.get_greeting_message(detected_language)
        default_response = self.language_manager.get_response("responses.default", detected_language)
        await update.message.reply_text(greeting + "\n" + default_response)

    async def handle_voice(self, update: Update, context: CallbackContext):
        """Handle voice messages."""
        logging.info("handle_voice triggered.")  # Add this line to confirm the method is called
        try:
            detected_language = await self.language_manager.process_voice(update, context)
            if detected_language:
                response = self.language_manager.get_response("responses.default", detected_language)
            else:
                response = self.language_manager.get_response("responses.error", "en")
            await update.message.reply_text(response)
        except Exception as e:
            logging.error(f"Error in handle_voice: {e}")
            await update.message.reply_text("Sorry, I couldn't process your voice message.")


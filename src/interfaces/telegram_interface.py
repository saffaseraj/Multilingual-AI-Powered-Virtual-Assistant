# =====================================================================
# Project: Multilingual AI Assistant
# Author: Saffa SERAJ
# Description: Handles all interactions with the Telegram Bot API.
# Date: 2024-11-25
# =====================================================================

import os
import uuid
from configparser import ConfigParser
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, CallbackContext

from ..core.assistant import VirtualAssistant
from ..shared.app_logger import sys_logger, msg_logger
from ..core.utils import get_botfather_token

class TelegramInterface:
    """
    Manages the Telegram bot interface for the Virtual Assistant.

    This class is responsible for:
    - Initializing the connection to the Telegram API.
    - Setting up handlers for different message types (text, voice, commands).
    - Receiving user input from Telegram.
    - Passing the input to the VirtualAssistant for processing.
    - Sending the assistant's response back to the user on Telegram.
    """

    def __init__(self, assistant: VirtualAssistant):
        """
        Initializes the TelegramInterface.

        Args:
            assistant (VirtualAssistant): An instance of the core assistant logic.
        """
        sys_logger.info("Initializing Telegram Interface...")
        self.assistant = assistant
        
        config = ConfigParser()
        config.read("config/bot.conf")
        token = get_botfather_token(config)

        if not token:
            sys_logger.critical("BotFather token not found. The application cannot start.")
            raise ValueError("BotFather token is missing from the configuration.")

        self.application = ApplicationBuilder().token(token).build()
        self._register_handlers()
        sys_logger.info("Telegram Interface initialized successfully.")

    def _register_handlers(self) -> None:
        """Registers all the necessary command and message handlers."""
        self.application.add_handler(CommandHandler("start", self._start_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self._handle_text))
        self.application.add_handler(MessageHandler(filters.VOICE, self._handle_voice))
        sys_logger.info("Telegram handlers registered.")

    def run(self) -> None:
        """Starts the Telegram bot and begins polling for messages."""
        sys_logger.info("Starting Telegram bot polling...")
        self.application.run_polling()
        sys_logger.info("Telegram bot polling has stopped.")

    async def _start_command(self, update: Update, context: CallbackContext) -> None:
        """Handles the /start command."""
        user_id = str(update.effective_user.id)
        msg_logger.info(f"Received /start command from user {user_id}")
        # Here you can fetch a canned greeting message from a config or the language manager
        await update.message.reply_text("Hello! I am your multilingual AI assistant. How can I help you today?")

    async def _handle_text(self, update: Update, context: CallbackContext) -> None:
        """Handles incoming text messages."""
        user_id = str(update.effective_user.id)
        message_text = update.message.text
        
        msg_logger.info(f"Received text message from user {user_id}")
        
        # Pass the text to the core assistant
        response_data = await self.assistant.process_message(user_id=user_id, text=message_text)
        
        # Send the response back to the user
        await update.message.reply_text(response_data.get('text', 'An error occurred.'))

    async def _handle_voice(self, update: Update, context: CallbackContext) -> None:
        """Handles incoming voice messages."""
        user_id = str(update.effective_user.id)
        msg_logger.info(f"Received voice message from user {user_id}")
        
        try:
            # 1. Download the voice file from Telegram
            voice_file = await context.bot.get_file(update.message.voice.file_id)
            
            # Create a unique file path to avoid conflicts
            temp_dir = "temp_audio"
            os.makedirs(temp_dir, exist_ok=True)
            file_path = os.path.join(temp_dir, f"{uuid.uuid4()}.ogg")
            
            await voice_file.download_to_drive(file_path)
            sys_logger.info(f"Voice message from user {user_id} downloaded to {file_path}")

            # 2. Pass the file path to the core assistant
            response_data = await self.assistant.process_message(user_id=user_id, voice_path=file_path)

            # 3. Send the response back to the user
            # (Future step: Check if response_data contains a voice response path and send it)
            await update.message.reply_text(response_data.get('text', 'An error occurred.'))

            # 4. Clean up the temporary file
            os.remove(file_path)

        except Exception as e:
            sys_logger.error(f"Error handling voice message for user {user_id}: {e}", exc_info=True)
            await update.message.reply_text("Sorry, there was an error processing your voice message.")
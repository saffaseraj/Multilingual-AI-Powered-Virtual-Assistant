# =====================================================================
# Project: Multilingual AI Assistant
# Author: Saffa SERAJ
# Description: Handles all interactions with the Telegram Bot API, now with
#              voice response, robust file handling, and multilingual support.
# Date: 2024-11-25
# =====================================================================

import os
import uuid
import json
from configparser import ConfigParser
from typing import Dict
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
    - Sending the assistant's response (text or voice) back to the user.
    """
    def __init__(self, assistant: VirtualAssistant, config: ConfigParser):
        sys_logger.info("Initializing Telegram Interface...")
        self.assistant = assistant
        self.config = config # Store config
        self.messages = {}
        
        token = get_botfather_token(self.config)

        if not token:
            sys_logger.critical("BotFather token not found. The application cannot start.")
            raise ValueError("BotFather token is missing from the configuration.")

        self.application = ApplicationBuilder().token(token).build()
        self._register_handlers()
        sys_logger.info("Telegram Interface initialized successfully.")
    
    # ... (The rest of the telegram_interface.py file remains the same as your latest version)
    def _get_message(self, key: str, lang: str) -> str:
        """
        Loads and retrieves a message from the corresponding language JSON file.
        Caches loaded files to avoid repeated disk I/O.
        """
        # Use a simple cache for message files
        if lang not in self.messages:
            try:
                with open(f"config/messages/{lang}.json", 'r', encoding='utf-8') as f:
                    self.messages[lang] = json.load(f)
            except FileNotFoundError:
                sys_logger.warning(f"Message file for lang '{lang}' not found. Falling back to 'en'.")
                with open("config/messages/en.json", 'r', encoding='utf-8') as f:
                    self.messages[lang] = json.load(f) # Cache 'en' under the requested lang to avoid re-checking
        
        # Traverse the keys (e.g., "greetings.start")
        try:
            msg_tree = self.messages[lang]
            for k in key.split('.'):
                msg_tree = msg_tree[k]
            return msg_tree
        except KeyError:
            sys_logger.error(f"Message key '{key}' not found for language '{lang}'.")
            return "Message not found."

    def _register_handlers(self) -> None:
        """Registers all the necessary command and message handlers."""
        self.application.add_handler(CommandHandler("start", self._start_command))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self._handle_text))
        self.application.add_handler(MessageHandler(filters.VOICE, self._handle_voice))
        sys_logger.info("Telegram handlers registered.")

    def run(self) -> None:
        """
        Starts the Telegram bot and begins polling for messages.
        # TODO: For production environments with high traffic, consider switching
        # to webhooks for better scalability and resource management.
        """
        sys_logger.info("Starting Telegram bot polling...")
        self.application.run_polling()
        sys_logger.info("Telegram bot polling has stopped.")

    async def _start_command(self, update: Update, context: CallbackContext) -> None:
        """Handles the /start command with multilingual support."""
        user = update.effective_user
        user_id = str(user.id)
        # Improvement 3: Use user's client language for a personalized greeting
        lang_code = user.language_code.split('-')[0] if user.language_code else 'en'
        
        msg_logger.info(f"Received /start command from user {user_id} with lang_code '{lang_code}'")
        
        greeting = self._get_message("greetings.start", lang_code)
        await update.message.reply_text(greeting)

    async def _handle_text(self, update: Update, context: CallbackContext) -> None:
        """Handles incoming text messages."""
        user_id = str(update.effective_user.id)
        message_text = update.message.text
        
        msg_logger.info(f"Received text message from user {user_id}")
        
        response_data = await self.assistant.process_message(user_id=user_id, text=message_text)
        
        await self._send_response(update, response_data)

    async def _handle_voice(self, update: Update, context: CallbackContext) -> None:
        """Handles incoming voice messages with robust temporary file cleanup."""
        user_id = str(update.effective_user.id)
        msg_logger.info(f"Received voice message from user {user_id}")
        
        temp_dir = "temp_audio"
        os.makedirs(temp_dir, exist_ok=True)
        file_path = os.path.join(temp_dir, f"{uuid.uuid4()}.ogg")
        
        try:
            voice_file = await context.bot.get_file(update.message.voice.file_id)
            await voice_file.download_to_drive(file_path)
            sys_logger.info(f"Voice message from user {user_id} downloaded to {file_path}")

            response_data = await self.assistant.process_message(user_id=user_id, voice_path=file_path)

            await self._send_response(update, response_data)

        except Exception as e:
            sys_logger.error(f"Error handling voice message for user {user_id}: {e}", exc_info=True)
            await update.message.reply_text("Sorry, there was an error processing your voice message.")
        
        finally:
            # Improvement 2: Ensure temporary file is always cleaned up
            if os.path.exists(file_path):
                os.remove(file_path)
                sys_logger.info(f"Cleaned up temporary voice file: {file_path}")

    async def _send_response(self, update: Update, response_data: Dict):
        """
        Sends a response to the user, choosing between text and voice.
        Also handles cleanup of generated voice files.
        """
        response_voice_path = response_data.get("voice_response_path")
        
        try:
            # Improvement 1: Send voice response if available
            if response_voice_path and os.path.exists(response_voice_path):
                sys_logger.info(f"Sending voice response: {response_voice_path}")
                with open(response_voice_path, "rb") as voice:
                    await update.message.reply_voice(voice=voice)
            else:
                await update.message.reply_text(response_data.get('text', 'An error occurred.'))
        finally:
            # Ensure generated voice file is cleaned up after sending
            if response_voice_path and os.path.exists(response_voice_path):
                os.remove(response_voice_path)
                sys_logger.info(f"Cleaned up generated voice file: {response_voice_path}")


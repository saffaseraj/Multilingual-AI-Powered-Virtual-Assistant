# =====================================================================
# Project: Multilingual Telegram AI Bot
# Author: Saffa SERAJ
# Description: This file is part of the Multilingual-Telegram-AI-Bot project,
#              a scalable, multilingual customer care bot integrated with Telegram.
#              Provides 24/7 support with text, voice, and AI-powered NLP.
# Date: 2024-11-24
# =====================================================================

"""Handles Telegram Bot operations including message handling and workflow orchestration."""
import subprocess
import sys
from core.appLogger import sys_logger, msg_logger, bll_logger
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton #Saffa: Just added for test
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, CallbackContext
from configparser import ConfigParser
from core.utils import get_botfather_token
from core.language_manager import LanguageManager
from core.appLogger import log_msg_event, log_sys_event

"""Initialize the BotManager and load configurations."""
class BotManager:
    def __init__(self):
        config = ConfigParser()  # Initialize ConfigParser
        config.read("config/bot.conf")  # Read bot.conf
        self.token = get_botfather_token(config)  # Retrieve token using get_botfather_token
        self.application = ApplicationBuilder().token(self.token).build()  # Build the Telegram bot application
        self.language_manager = LanguageManager()
        self.toxicity_levels = {}

        # Register command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("request_contact", self.request_contact))  # Contact sharing command
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text))
        self.application.add_handler(MessageHandler(filters.VOICE, self.handle_voice))
        self.application.add_handler(MessageHandler(filters.CONTACT, self.handle_contact))

    def run(self):
        # Log bot starting
        sys_logger.info("Initializing BotManager with configurations.")
        """Run the bot application."""
        self.application.run_polling()

    async def start_command(self, update: Update, context: CallbackContext):
        """Handle the /start command and send the greeting and default messages."""
        default_language = "fa"  # Default to Persian
        greeting = self.language_manager.get_greeting_message(default_language)
        default_response = self.language_manager.get_response("responses.default", default_language)
        await update.message.reply_text(greeting + "\n" + default_response)

    async def request_contact(self, update: Update, context: CallbackContext):
        """Request the user's phone number."""
        keyboard = [[KeyboardButton("Share Phone Number", request_contact=True)]]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
        await update.message.reply_text("Please share your phone number:", reply_markup=reply_markup)

    async def handle_contact(self, update: Update, context: CallbackContext):
        """Handle contact information shared by the user."""
        contact = update.message.contact
        if contact:
            phone_number = contact.phone_number
            user_id = contact.user_id
            log_msg_event(user_id, "Contact", f"Phone number shared: {phone_number}")
            await update.message.reply_text("Thank you for sharing your contact information!")

    async def handle_text(self, update: Update, context: CallbackContext):
        """Handle text messages."""
        telegram_user = update.effective_user
        user_id = telegram_user.id
        user_details = {
            "username": telegram_user.username or "N/A",
            "first_name": telegram_user.first_name or "N/A",
            "last_name": telegram_user.last_name or "N/A",
            "phone_number": "Hidden phone number"  # Default if phone number is not shared as it requires special permission
        }

        # Check if user shared their contact info via a keyboard request
        if update.message.contact and update.message.contact.phone_number:
            user_details["phone_number"] = update.message.contact.phone_number

        # Log user details in msg_logger
        msg_logger.info(f"[Text][{user_details}] User details: {user_details}")

        try:
            # Process user message
            message_text = update.message.text
            is_toxic = self.language_manager.check_toxicity(message_text)
            detected_language = await self.language_manager.detect_language(message_text)

            # Log the text message event
            log_msg_event(
                user_details, 
                "Text", 
                f"User sent: {message_text}. Detected language: {detected_language}. Toxicity: {is_toxic}"
            )

            # Send a reply to the user
            await update.message.reply_text(
                f"Your message was detected as: {detected_language}. Thank you!"
            )
        except Exception as e:
            sys_logger.error(f"Error in handle_text for user {user_id}: {e}")
            await update.message.reply_text("Sorry, an error occurred while processing your message.")

    async def handle_voice(self, update: Update, context: CallbackContext):
        """Handle voice messages."""
        telegram_user = update.effective_user
        user_id = telegram_user.id
        user_details = {
            "username": telegram_user.username or "N/A",
            "first_name": telegram_user.first_name or "N/A",
            "last_name": telegram_user.last_name or "N/A",
            "phone_number": "Hidden phone number"  # Default if phone number is not shared as it requires special permission
        }

        # Check if user shared their contact info via a keyboard request
        if update.message.contact and update.message.contact.phone_number:
            user_details["phone_number"] = update.message.contact.phone_number

        # Log user details
        log_msg_event(user_details, "Voice", "User details received.")

        try:
            # Step 1: Download voice message
            file = await context.bot.get_file(update.message.voice.file_id)
            file_path = "voice_message.ogg"
            await file.download_to_drive(file_path)
            log_msg_event(user_details, "Voice", f"Voice message downloaded to {file_path}.")

            # Step 2: Convert to .wav
            wav_file = "voice_message.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-i", file_path, wav_file],
                stdout=sys.stdout,  # Redirect FFmpeg stdout to sys.stdout
                stderr=sys.stderr,  # Redirect FFmpeg stderr to sys.stderr
                check=True
            )
            log_sys_event(f"[Voice][{user_details}] Voice message converted to {wav_file}.")

            # Step 3: Transcribe
            transcription = self.language_manager.transcribe_audio(wav_file)  # Define the transcription variable
            if transcription:
                # Perform toxicity check
                is_toxic = self.language_manager.check_toxicity(transcription)
                log_sys_event(f"Toxicity check result: {is_toxic}")

                # Perform language detection
                detected_language = await self.language_manager.detect_language(transcription)
                log_msg_event(user_details, "Voice", f"Detected language: {detected_language}")
            else:
                log_sys_event(f"Transcription failed for user {user_details}.")
                await update.message.reply_text("Sorry, I couldn't understand the voice message.")

        except Exception as e:
            sys_logger.error(f"Error in handle_voice for user {user_details}: {e}")
            await update.message.reply_text("Sorry, an error occurred while processing your voice message.")


    def is_blacklisted(self, user_id):
        """Check if a user is blacklisted."""
        try:
            with open("black_listed.txt", "r") as f:
                blacklisted_users = f.read().splitlines()
            return str(user_id) in blacklisted_users
        except FileNotFoundError:
            return False

    def increment_toxicity_count(self, user_id):
        """Increment toxicity level and handle escalation."""
        try:
            user_toxicity = self.toxicity_levels.get(user_id, 0) + 1
            self.toxicity_levels[user_id] = user_toxicity

            if user_toxicity > 7:
                self.blacklist_user(user_id)

            return min(user_toxicity, 7)
        except Exception as e:
            sys_logger.error(f"Error incrementing toxicity count: {e}")
            return 1

    def blacklist_user(self, user_id):
        """Add a user to the blacklist."""
        with open("black_listed.txt", "a") as f:
            f.write(f"{user_id}\n")
        sys_logger.info(f"[Blacklist] User {user_id} added to blacklist.")
        bll_logger.info(f"[Blacklist] User {user_id} added to blacklist.")
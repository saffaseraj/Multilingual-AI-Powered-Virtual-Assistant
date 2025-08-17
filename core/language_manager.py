
# =====================================================================
# Project: Multilingual Telegram AI Bot
# Author: Saffa SERAJ
# Description: This file is part of the Multilingual-Telegram-AI-Bot project,
#              a scalable, multilingual customer care bot integrated with Telegram.
#              Provides 24/7 support with text, voice, and AI-powered NLP.
# Date: 2024-11-24
# =====================================================================

"""Manages multilingual NLP tasks including language detection and toxicity analysis."""
import os
import re
import json
import subprocess
from transformers import pipeline
import whisper
from langdetect import detect
import speech_recognition as sr
from core.appLogger import log_msg_event, log_sys_event, sys_logger, msg_logger

def contains_persian_characters(text):
        """
        Check if the given text contains Persian-specific characters.
        """
        # Persian Unicode range includes characters from \u0600 to \u06FF
        # Additional specific Persian characters can be added to this pattern
        persian_characters_pattern = r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]"
        return bool(re.search(persian_characters_pattern, text))

"""Initializes the AI pipelines for language detection and toxicity analysis."""
class LanguageManager:
    def __init__(self):
        # Initialize AI models
        self.language_detector = pipeline(
            "text-classification",
            model="papluca/xlm-roberta-base-language-detection",
            framework="pt")
        self.toxicity_detector = pipeline(
            "text-classification",
            model="unitary/toxic-bert")
        self.recognizer = sr.Recognizer()  # Speech-to-Text Recognition

    def transcribe_audio(self, file_path):
        """Transcribe audio using OpenAI Whisper."""
        try:
            model = whisper.load_model("tiny")
            result = model.transcribe(file_path)
            return result.get("text", "").strip()
        except Exception as e:
            sys_logger.error(f"Error in transcribe_audio: {e}")
            return None

    def load_messages(self, language):
        """Load messages for a given language."""
        try:
            with open(f"config/messages/{language}.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            sys_logger.warning(f"Messages file for {language} not found. Falling back to English.")
            with open("config/messages/en.json", "r", encoding="utf-8") as f:
                return json.load(f)

    def check_toxicity(self, text):
        """Check if the input text contains toxic language."""
        try:
            result = self.toxicity_detector(text)
            is_toxic = result[0]["label"] == "toxic" and result[0]["score"] > 0.7
            log_sys_event(f"Toxicity check for text: {text} | Result: {is_toxic}")
            return is_toxic
        except Exception as e:
            log_sys_event(f"Error in check_toxicity: {e}", level="error")
            return False

    def get_response(self, key, language):
        """Fetch the appropriate response for a given key and language."""
        messages = self.load_messages(language)
        keys = key.split(".")
        try:
            for k in keys:
                messages = messages[k]
            return messages
        except KeyError:
            sys_logger.warning(f"Key {key} not found in {language}.json.")
            return "Response not found."

    def get_greeting_message(self, language):
        """Get the greeting message for a given language."""
        return self.get_response("greetings", language)

    async def detect_language(self, text):
        """Detect the language of the provided text with adjustments for Persian."""
        try:
            result = self.language_detector(text)
            detected_language = result[0]["label"] if result else "en"

            # Check if detection needs overriding
            if detected_language == "ur" and contains_persian_characters(text):
                detected_language = "fa"

            sys_logger.info(f"Detected language: {detected_language}")
            return detected_language
        except Exception as e:
            sys_logger.error(f"Error in detect_language: {e}")
            return "en"

    def contains_persian_characters(text):
        """Check if the text contains Persian-specific Unicode characters."""
        persian_chars = set("آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی")
        return any(char in persian_chars for char in text)

    async def process_voice(self, update, context):
        """Process a voice message and detect the language."""
        try:
            user_id = update.effective_user.id  # Extract the user ID from the update object
            # Step 1: Download the voice message
            file = await context.bot.get_file(update.message.voice.file_id)
            file_path = "voice_message.ogg"
            await file.download_to_drive(file_path)
            sys_logger.info(f"Voice message downloaded to {file_path}.")
            log_msg_event(f"Voice message downloaded for user {user_id} at {file_path}")

            # Step 2: Convert .ogg to .wav using ffmpeg
            wav_file = "voice_message.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-i", file_path, wav_file],
                check=True,
                capture_output=True,
                text=True
            )
            sys_logger.info(f"FFmpeg conversion successful. WAV file: {wav_file}")
            log_sys_event(f"Voice message converted to WAV for user {user_id}")


            # Step 3: Transcribe the audio using Whisper
            transcription = self.transcribe_audio(wav_file)  # Ensure this calls your Whisper transcription method
            if not transcription:
                log_msg_event(user_id, "Voice message transcription failed", level="error")
                sys_logger.error("Whisper transcription returned an empty result.")
                await context.bot.send_message(chat_id=update.effective_chat.id, text="Sorry, I couldn't understand the voice message.")
                return None

            sys_logger.info(f"Transcribed text: {transcription}")
            log_msg_event(user_id, transcription)

            # Step 4: Detect the language of the transcription
            detected_language = await self.detect_language(transcription)
            sys_logger.info(f"Detected language from voice: {detected_language}")
            log_msg_event(user_id, transcription, f"Language detected: {detected_language}")

            # Step 5: Respond in the detected language
            response_message = self.get_response("responses.default", detected_language)
            await context.bot.send_message(chat_id=update.effective_chat.id, text=response_message)

            return detected_language

        except Exception as e:
            sys_logger.error(f"Error in process_voice: {e}")
            log_sys_event(f"Error in process_voice for user {user_id}: {e}", level="error")
            await context.bot.send_message(chat_id=update.effective_chat.id, text="Sorry, there was an error processing your voice message.")
            return None
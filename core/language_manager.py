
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
import json
import subprocess
from transformers import pipeline
from langdetect import detect
import speech_recognition as sr
import logging

logging.basicConfig(level=logging.INFO)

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
        self.recognizer = sr.Recognizer() # @Saffa S.: Speech-to-Text Recognition

    def load_messages(self, language):
        """Load messages for a given language."""
        try:
            with open(f"config/messages/{language}.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            logging.warning(f"Messages file for {language} not found. Falling back to English.")
            with open("config/messages/en.json", "r", encoding="utf-8") as f:
                return json.load(f)
            
        # Log successful pipeline initialization
        logging.info("AI pipelines initialized successfully.")

    def get_response(self, key, language):
        """Fetch the appropriate response for a given key and language."""
        messages = self.load_messages(language)
        keys = key.split(".")
        try:
            for k in keys:
                messages = messages[k]
            return messages
        except KeyError:
            logging.warning(f"Key {key} not found in {language}.json.")
            return "Response not found."

    async def detect_language(self, text):
        """Detect the language of the provided text."""
        try:
            result = self.language_detector(text)
            detected_language = result[0]["label"] if result else "en"
            logging.info(f"Detected language: {detected_language}")
            return detected_language
        except Exception as e:
            logging.error(f"Error in detect_language: {e}")
            return "en"

    async def process_voice(self, update, context):
        """Process a voice message and detect the language."""
        try:
            file = await context.bot.get_file(update.message.voice.file_id)
            file_path = "voice_message.ogg"
            await file.download_to_drive(file_path)

            subprocess.run(["ffmpeg", "-y", "-i", file_path, "voice_message.wav"], check=True)

            with sr.AudioFile("voice_message.wav") as source:
                audio = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio)
                logging.info(f"Recognized text from voice: {text}")
                return await self.detect_language(text)
        except Exception as e:
            logging.error(f"Error in process_voice: {e}")
            return None

    def get_greeting_message(self, language):
        """Get the greeting message for a given language."""
        return self.get_response("greetings", language)
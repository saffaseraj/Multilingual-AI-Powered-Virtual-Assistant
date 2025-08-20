# =====================================================================
# Project: Multilingual AI Assistant
# Author: Saffa SERAJ
# Description: Manages language-related NLP tasks like detection, transcription, and toxicity analysis.
# Date: 2024-11-25
# =====================================================================

import json
import re
from typing import Dict, Any, Optional

import whisper
from transformers import pipeline
from ..shared.app_logger import sys_logger

def _contains_persian_characters(text: str) -> bool:
    """
    Checks if the given text contains Persian-specific characters.
    Helper function for language detection refinement.

    Args:
        text (str): The input text to check.

    Returns:
        bool: True if Persian characters are found, False otherwise.
    """
    # Using a more comprehensive range for Arabic script including Persian characters
    persian_pattern = r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]"
    return bool(re.search(persian_pattern, text))

class LanguageManager:
    """
    Handles all language processing tasks for the assistant.

    This class is responsible for loading necessary models and providing
    methods for speech-to-text, language detection, and toxicity analysis.
    It operates independently of any user interface.

    Attributes:
        language_detector: A pipeline for detecting the language of a text.
        toxicity_detector: A pipeline for classifying text toxicity.
        whisper_model: The loaded OpenAI Whisper model for audio transcription.
    """

    def __init__(self, whisper_model_size: str = "tiny"):
        """
        Initializes the LanguageManager and loads all required AI models.

        Args:
            whisper_model_size (str): The size of the Whisper model to load
                                      (e.g., "tiny", "base", "small").
        """
        sys_logger.info("Initializing LanguageManager...")
        try:
            # 1. Load language detection model
            self.language_detector = pipeline(
                "text-classification",
                model="papluca/xlm-roberta-base-language-detection"
            )
            # 2. Load toxicity detection model
            self.toxicity_detector = pipeline(
                "text-classification",
                model="unitary/toxic-bert"
            )
            # 3. Load Whisper model ONCE for efficiency
            sys_logger.info(f"Loading Whisper model: '{whisper_model_size}'...")
            self.whisper_model = whisper.load_model(whisper_model_size)
            sys_logger.info("Whisper model loaded successfully.")

        except Exception as e:
            sys_logger.critical(f"Failed to initialize a model in LanguageManager: {e}", exc_info=True)
            raise

        sys_logger.info("LanguageManager initialized successfully.")

    def transcribe_audio(self, file_path: str) -> Optional[str]:
        """
        Transcribes an audio file to text using the pre-loaded Whisper model.

        Args:
            file_path (str): The path to the audio file (e.g., .wav, .mp3, .ogg).

        Returns:
            Optional[str]: The transcribed text, or None if transcription fails.
        """
        try:
            sys_logger.info(f"Transcribing audio file: {file_path}")
            result = self.whisper_model.transcribe(file_path)
            transcribed_text = result.get("text", "").strip()
            sys_logger.info(f"Transcription result: '{transcribed_text}'")
            return transcribed_text
        except Exception as e:
            sys_logger.error(f"Error during audio transcription: {e}", exc_info=True)
            return None

    def check_toxicity(self, text: str) -> bool:
        """
        Checks if the input text contains toxic language.

        Args:
            text (str): The text to analyze.

        Returns:
            bool: True if the text is classified as toxic, False otherwise.
        """
        try:
            result = self.toxicity_detector(text)
            # The model returns a list of dictionaries, e.g., [{'label': 'toxic', 'score': 0.9}]
            is_toxic = result[0]["label"] == "toxic" and result[0]["score"] > 0.7
            return is_toxic
        except Exception as e:
            sys_logger.error(f"Error in check_toxicity: {e}", exc_info=True)
            return False

    async def detect_language(self, text: str) -> str:
        """
        Detects the language of the provided text.
        Includes a special rule to differentiate Persian from Urdu.

        Args:
            text (str): The text to analyze.

        Returns:
            str: The detected language code (e.g., "fa", "en"). Defaults to "en".
        """
        try:
            if not text:
                return "en" # Default language for empty string
                
            result = self.language_detector(text)
            detected_language = result[0]["label"] if result else "en"

            # Refinement: If model detects Urdu, double-check for Persian characters
            if detected_language == "ur" and _contains_persian_characters(text):
                sys_logger.info("Language detected as 'ur' but contains Persian chars, overriding to 'fa'.")
                return "fa"

            return detected_language
        except Exception as e:
            sys_logger.error(f"Error in detect_language: {e}", exc_info=True)
            return "en" # Fallback to English on error
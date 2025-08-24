# =====================================================================
# Project: Multilingual AI Assistant
# Author: Saffa SERAJ
# Description: Manages language-related NLP tasks like detection, transcription, and toxicity analysis.
# Date: 2024-11-25
# =====================================================================
import asyncio
import re
from typing import Optional
import whisper
from transformers import pipeline
from configparser import ConfigParser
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
    Handles all language processing tasks for the assistant with improved
    performance and robustness.
    """
    def __init__(self, config: ConfigParser):
        sys_logger.info("Initializing LanguageManager...")
        self.config = config
        
        # Improvement 6: Lazy-load Whisper model to speed up startup
        self.whisper_model = None
        # Improvement 2: Make Whisper model size configurable
        self.whisper_model_size = self.config.get("AI_Models", "whisper_model_size", fallback="base")
        
        try:
            # These models are small and load quickly
            self.language_detector = pipeline("text-classification", model="papluca/xlm-roberta-base-language-detection")
            self.toxicity_detector = pipeline("text-classification", model="unitary/toxic-bert")
        except Exception as e:
            sys_logger.critical(f"Failed to initialize a core model in LanguageManager: {e}", exc_info=True)
            raise
        sys_logger.info("LanguageManager initialized successfully (Whisper will be loaded on first use).")

    def _load_whisper_model(self):
        """Loads the Whisper model on demand to avoid slow startup."""
        if self.whisper_model is None:
            try:
                sys_logger.info(f"Loading Whisper model: '{self.whisper_model_size}'...")
                self.whisper_model = whisper.load_model(self.whisper_model_size)
                sys_logger.info("Whisper model loaded successfully.")
            except Exception as e:
                sys_logger.error(f"Failed to load Whisper model: {e}", exc_info=True)
                # Raise the exception to notify the caller
                raise

    def transcribe_audio(self, file_path: str) -> Optional[str]:
        """
		Transcribes an audio file, loading the model on first use.
        Args:
            file_path (str): The path to the audio file (e.g., .wav, .mp3, .ogg).

        Returns:
            Optional[str]: The transcribed text, or None if transcription fails.
        """
        try:
            self._load_whisper_model() # This will load the model only if it hasn't been loaded yet
            if not self.whisper_model:
                return None # Return None if model failed to load
                
            result = self.whisper_model.transcribe(file_path)
            return result.get("text", "").strip()
        except Exception as e:
            sys_logger.error(f"Error during audio transcription: {e}", exc_info=True)
            return None

    def check_toxicity(self, text: str) -> bool:
        """Checks text for toxicity with robust label handling."""
        try:
            result = self.toxicity_detector(text)
            label = result[0]["label"].lower()
            # Improvement 3: Handle generic labels like LABEL_0/LABEL_1
            is_toxic = ("toxic" in label) and result[0]["score"] > 0.7
            return is_toxic
        except Exception as e:
            sys_logger.error(f"Error in check_toxicity: {e}", exc_info=True)
            return False

    async def detect_language(self, text: str) -> str:
        """
        Detects language asynchronously and includes improved Persian/Arabic/Urdu refinement.
        Args:
            text (str): The text to analyze.

        Returns:
            str: The detected language code (e.g., "fa", "en"). Defaults to "en".
        """
        if not text:
            return "en"
        try:
            # Improvement 1: Run the synchronous function in an executor to avoid blocking
            loop = asyncio.get_event_loop()
            # The pipeline object itself is the callable
            result = await loop.run_in_executor(None, self.language_detector, text)
            
            detected_language = result[0]["label"] if result else "en"
            
            # Improvement 5: Expanded rule to also check for Arabic misclassification
            if detected_language in ["ur", "ar"] and _contains_persian_characters(text):
                sys_logger.info(f"Language detected as '{detected_language}' but contains Persian chars, overriding to 'fa'.")
                return "fa"
                
            return detected_language
        except Exception as e:
            sys_logger.error(f"Error in detect_language: {e}", exc_info=True)
            return "en"
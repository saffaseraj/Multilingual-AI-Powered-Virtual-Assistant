
# =====================================================================
# Project: Multilingual Telegram AI Bot
# Author: Saffa SERAJ
# Description: This file is part of the Multilingual-Telegram-AI-Bot project,
#              a scalable, multilingual customer care bot integrated with Telegram.
#              Provides 24/7 support with text, voice, and AI-powered NLP.
# Date: 2024-11-24
# =====================================================================

"""Utility functions for encryption and file management."""
import os
from cryptography.fernet import Fernet
from dotenv import load_dotenv
from ..shared.app_logger import sys_logger
from configparser import ConfigParser

# Key path
KEY_PATH = "config/encryption_key.key"

def get_or_create_encryption_key():
    """
    Generate or retrieve an encryption key, ensuring secure storage.
    Ensures that the encryption key exists. Generates one if missing.
    Returns the encryption key as bytes.
    """
    os.makedirs("config", exist_ok=True)  # Ensure the config directory exists

    if not os.path.exists(KEY_PATH):
        # Generate and save a new key
        key = Fernet.generate_key()
        with open(KEY_PATH, "wb") as key_file:
            key_file.write(key)
            # Log encryption key creation
            sys_logger.info("Encryption key generated successfully.")
        print(f"Encryption key generated and saved to {KEY_PATH}")
    else:
        # Read the existing key
        with open(KEY_PATH, "rb") as key_file:
            key = key_file.read()
        print(f"Encryption key loaded from {KEY_PATH}")

    return key

def encrypt_config(data):
    """
    Encrypts a string using the encryption key.
    """
    key = get_or_create_encryption_key()
    f = Fernet(key)
    return f.encrypt(data.encode()).decode()

def decrypt_config(data):
    """
    Decrypts a string using the encryption key.
    """
    key = get_or_create_encryption_key()
    f = Fernet(key)
    return f.decrypt(data.encode()).decode()

def get_botfather_token(config):
    """
    Retrieves and encrypts the BotFather token if needed.
    """
    encrypted_token = config.get("General", "BotFatherToken", fallback=None)

    # If token is already encrypted, return it
    if encrypted_token and not encrypted_token.startswith("gAAAA"):
        return decrypt_config(encrypted_token)

    # Otherwise, load from .env or GUI Back-Office
    load_dotenv()
    token = os.getenv("BOT_TOKEN")

    if token is None:
        raise ValueError("BotFather Token not found in .env or GUI Back-Office input.")

    # Encrypt the token and save it back to the config file
    encrypted_token = encrypt_config(token)
    config.set("General", "BotFatherToken", encrypted_token)
    with open("config/bot.conf", "w") as configfile:
        config.write(configfile)

    return token
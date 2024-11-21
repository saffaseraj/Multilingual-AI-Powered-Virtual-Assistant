import os
import subprocess
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext
from transformers import pipeline
import torch
import speech_recognition as sr

# Load environment variables
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Initialize the language detection and toxicity detection models
# Dynamically determine device (GPU 0 or -1 CPU)
device = 0 if torch.cuda.is_available() else -1
language_detector = pipeline("text-classification", model="papluca/xlm-roberta-base-language-detection", framework="pt", device = device)
toxicity_detector = pipeline("text-classification", model="unitary/toxic-bert", device = device)

# Speech recognition setup
recognizer = sr.Recognizer()

# Define the /start command
async def start(update: Update, context: CallbackContext) -> None:
    greeting = "سلام! شما با دفتر ما در فلانشهر تماس گرفته‌اید. من راهنمای مجازی شما هستم. امروز چه کمکی از من برای شما ساخته‌ست؟"
    instructions = "\n\nPlease select or say your preferred language for our conversation."
    await update.message.reply_text(greeting + instructions)

# Handle text messages and detect language and toxicity
async def handle_text(update: Update, context: CallbackContext) -> None:
    user_text = update.message.text
    detected_language = language_detector(user_text)[0]['label']

    # Check for offensive or toxic content
    toxicity_result = toxicity_detector(user_text)[0]
    if toxicity_result['label'] == 'toxic' and toxicity_result['score'] > 0.7:
        if detected_language == "fa":
            response = "لطفاً از کلمات نامناسب استفاده نکنید."
        elif detected_language == "en":
            response = "Please do not use inappropriate language."
        elif detected_language == "it":
            response = "Per favore, non usare un linguaggio inappropriato."
        elif detected_language == "tr":
            response = "Lütfen uygunsuz dil kullanmayın."
        elif detected_language == "ar":
            response = "يرجى عدم استخدام لغة غير لائقة."
        else:
            response = "Please keep the conversation respectful."
    else:
        # Define the initial greeting in different languages
        if detected_language == "fa":  # Persian
            response = "سلام! شما با دفتر ما در فلانشهر تماس گرفته‌اید. من راهنمای مجازی شما هستم. امروز چه کمکی از من برای شما ساخته‌ست؟"
        elif detected_language == "en":  # English
            response = "Hello! You have reached our office in [City Name]. I am your virtual assistant. How can I assist you today?"
        elif detected_language == "it":  # Italian
            response = "Ciao! Hai contattato il nostro ufficio a [Nome della città]. Sono il tuo assistente virtuale. Come posso aiutarti oggi?"
        elif detected_language == "tr":  # Turkish
            response = "Merhaba! [Şehir Adı]’ndeki ofisimize ulaştınız. Ben sanal asistanınızım. Bugün size nasıl yardımcı olabilirim?"
        elif detected_language == "ar":  # Arabic
            response = "مرحبًا! لقد اتصلت بمكتبنا في [اسم المدينة]. أنا مساعدك الافتراضي. كيف يمكنني مساعدتك اليوم؟"
        else:
            response = f"Language detected: {detected_language}. How can I assist you?"

    await update.message.reply_text(response)

# Handle voice messages and convert to text
async def handle_voice(update: Update, context: CallbackContext) -> None:
    # Download the voice message file
    file = await context.bot.get_file(update.message.voice.file_id)
    await file.download_to_drive("voice_message.ogg")

    # Convert OGG to WAV using ffmpeg
    subprocess.run(["ffmpeg", "-i", "voice_message.ogg", "voice_message.wav"], check=True)

    # Convert the voice file to text
    try:
        with sr.AudioFile("voice_message.wav") as source:
            audio = recognizer.record(source)
            text = recognizer.recognize_google(audio)
            detected_language = language_detector(text)[0]['label']

            # Check for offensive or toxic content
            toxicity_result = toxicity_detector(text)[0]
            if toxicity_result['label'] == 'toxic' and toxicity_result['score'] > 0.7:
                if detected_language == "fa":
                    response = "لطفاً از کلمات نامناسب استفاده نکنید."
                elif detected_language == "en":
                    response = "Please do not use inappropriate language."
                elif detected_language == "it":
                    response = "Per favore, non usare un linguaggio inappropriato."
                elif detected_language == "tr":
                    response = "Lütfen uygunsuz dil kullanmayın."
                elif detected_language == "ar":
                    response = "يرجى عدم استخدام لغة غير لائقة."
                else:
                    response = "Please keep the conversation respectful."
            else:
                # Define responses in different languages
                if detected_language == "fa":
                    response = "سلام! من می‌توانم به شما کمک کنم. لطفاً بفرمایید چه خدمتی از دست من برمی‌آید؟"
                elif detected_language == "en":
                    response = "Hello! How can I assist you today?"
                elif detected_language == "it":
                    response = "Ciao! Come posso aiutarti oggi?"
                elif detected_language == "tr":
                    response = "Merhaba! Size nasıl yardımcı olabilirim?"
                elif detected_language == "ar":
                    response = "مرحبًا! كيف يمكنني مساعدتك اليوم؟"
                else:
                    response = f"Language detected: {detected_language}. How can I assist you?"

            await update.message.reply_text(response)
    except Exception as e:
        await update.message.reply_text("Sorry, I couldn't process your voice message. Please try again.")

# Set up the application
application = Application.builder().token(BOT_TOKEN).build()

# Add handlers
application.add_handler(CommandHandler("start", start))
application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
application.add_handler(MessageHandler(filters.VOICE, handle_voice))

# Run the bot
application.run_polling()
## This is a very minimal version just shows a greeting message including
## an offer for selecting desired language.
## If any voice message is sent, this version doesn't NLP the voice
## This version just detects the language user's speaking in his text message
## but the bot still doesnt switch his language accordingly

import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext
from transformers import pipeline
import speech_recognition as sr

# Load environment variables
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Initialize the language detection model
language_detector = pipeline("text-classification", model="papluca/xlm-roberta-base-language-detection", framework="pt")

# Speech recognition setup
recognizer = sr.Recognizer()

# Define the /start command
async def start(update: Update, context: CallbackContext) -> None:
    greeting = "سلام! شما با دفتر ما در فلانشهر تماس گرفته‌اید. من راهنمای مجازی شما هستم. امروز چه کمکی از من برای شما ساخته‌ست؟"
    instructions = "\n\nPlease select or say your preferred language for our conversation."
    await update.message.reply_text(greeting + instructions)

# Handle text messages and detect language
async def handle_text(update: Update, context: CallbackContext) -> None:
    user_text = update.message.text
    detected_language = language_detector(user_text)[0]['label']
    
    if detected_language == "fa":  # "fa" is the code for Persian
        response = "شما به زبان فارسی صحبت می‌کنید. چگونه می‌توانم کمک کنم؟"
    elif detected_language == "en":
        response = "You are speaking in English. How can I assist you?"
    else:
        response = f"Language detected: {detected_language}. How can I assist you?"
    
    await update.message.reply_text(response)

# Handle voice messages (for future implementation)
async def handle_voice(update: Update, context: CallbackContext) -> None:
    # Download the voice message file
    file = await context.bot.get_file(update.message.voice.file_id)
    file.download("voice_message.ogg")

    # Convert the voice file to text
    try:
        with sr.AudioFile("voice_message.ogg") as source:
            audio = recognizer.record(source)
            text = recognizer.recognize_google(audio)
            # Detect language of the transcribed text
            detected_language = language_detector(text)[0]['label']
            
            if detected_language == "fa":
                response = "شما به زبان فارسی صحبت می‌کنید. چگونه می‌توانم کمک کنم؟"
            elif detected_language == "en":
                response = "You are speaking in English. How can I assist you?"
            else:
                response = f"Language detected: {detected_language}. How can I assist you?"
            
            await update.message.reply_text(response)
    except Exception as e:
        await update.message.reply_text("Sorry, I couldn't process your voice message. Please try again.")

# Set up the application
application = Application.builder().token(BOT_TOKEN).build()

# Add handlers
application.add_handler(CommandHandler("start", start))
application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
application.add_handler(MessageHandler(filters.VOICE, handle_voice))

# Run the bot
application.run_polling()

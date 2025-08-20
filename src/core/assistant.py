from typing import Dict, Any, Optional

from .language_manager import LanguageManager
from .local_llm import LocalLLM
from .knowledge_base import KnowledgeBase
from ..shared.app_logger import sys_logger, msg_logger

class VirtualAssistant:
    def __init__(self, language_manager: LanguageManager, llm: LocalLLM, kb: KnowledgeBase):
        sys_logger.info("Initializing Virtual Assistant...")
        self.lang_manager = language_manager
        self.llm = llm
        self.kb = kb
        sys_logger.info("Virtual Assistant initialized successfully.")

    async def process_message(self, user_id: str, text: Optional[str] = None, voice_path: Optional[str] = None) -> Dict[str, Any]:
        try:
            if voice_path:
                transcribed_text = self.lang_manager.transcribe_audio(voice_path)
                if not transcribed_text:
                    return {'text': "Sorry, I couldn't understand the audio.", 'language': 'en'}
                user_query = transcribed_text
            elif text:
                user_query = text
            else:
                raise ValueError("Either text or voice_path must be provided.")
            
            msg_logger.info(f"User '{user_id}' said: '{user_query}'")

            detected_language = await self.lang_manager.detect_language(user_query)
            
            # Search the Knowledge Base (without language filter)
            relevant_context = self.kb.search(query=user_query)
            context_str = "\n".join(relevant_context)
            sys_logger.info(f"Retrieved context for user '{user_id}':\n---{context_str}\n---")

            # Generate a response using the LLM (without language instruction)
            final_response_text = self.llm.generate_response(
                context=context_str,
                user_query=user_query
            )
            msg_logger.info(f"Assistant response for '{user_id}': '{final_response_text}'")
            
            return {
                'text': final_response_text,
                'language': detected_language
            }
        except Exception as e:
            sys_logger.error(f"An error occurred in process_message for user {user_id}: {e}", exc_info=True)
            return {'text': "I'm sorry, an unexpected error occurred.", 'language': 'en'}

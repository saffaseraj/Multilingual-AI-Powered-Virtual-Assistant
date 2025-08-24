# src/core/local_llm.py (v1.7 - FINAL VERSION with Manual Chat Template)

import os
from typing import Dict, List
from llama_cpp import Llama
from ..shared.app_logger import sys_logger

FALLBACK_NO_CONTEXT: Dict[str, str] = {
    "fa": "متاسفانه در حال حاضر اطلاعاتی در این زمینه در پایگاه دانش من وجود ندارد.",
    "en": "I don’t have sufficient information in my knowledge base to answer this question.",
}

MODEL_PATH = os.path.join("data", "models", "Meta-Llama-3-8B-Instruct.Q4_K_M.gguf")

class LocalLLM:
    """Wrapper for a local GGUF model using llama-cpp-python."""

    def __init__(self):
        self.model_name = MODEL_PATH
        sys_logger.info(f"Initializing LocalLLM with model: '{self.model_name}'...")
        
        if not os.path.exists(self.model_name):
            error_msg = f"Model file not found at {self.model_name}. Please download it first."
            sys_logger.critical(error_msg)
            raise FileNotFoundError(error_msg)

        try:
            self.model = Llama(
                model_path=self.model_name,
                n_ctx=4096,
                n_gpu_layers=-1,
                verbose=False
            )
            sys_logger.info(f"LocalLLM '{self.model_name}' initialized successfully on GPU.")
        except Exception as e:
            sys_logger.critical(f"Failed to load local GGUF model. Error: {e}", exc_info=True)
            self.model = None

    def _create_llama3_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Manually creates a prompt string that follows the Llama 3 Instruct format."""
        prompt = "<|begin_of_text|>"
        for message in messages:
            role = message["role"]
            content = message["content"]
            prompt += f"<|start_header_id|>{role}<|end_header_id|>\n\n{content}<|eot_id|>"
        
        # Add the final header to prompt the assistant's response
        prompt += "<|start_header_id|>assistant<|end_header_id|>\n\n"
        return prompt

    def generate_response(self, context: str, user_query: str, language: str = 'en') -> str:
        if not self.model:
            return FALLBACK_NO_CONTEXT.get(language, FALLBACK_NO_CONTEXT["en"])

        if not context or not context.strip():
            context = "No specific context provided."

        system_prompt = "You are a helpful assistant. Answer the user's question based on the provided context. Respond in the same language as the user's question."
        user_prompt = f"Context:\n---\n{context}\n---\nQuestion: {user_query}"
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            # Manually build the prompt string instead of using apply_chat_template
            prompt = self._create_llama3_prompt(messages)

            outputs = self.model(
                prompt=prompt,
                max_tokens=512,
                temperature=0.3,
                top_p=0.9,
                stop=["<|eot_id|>"],
                echo=False
            )
            
            response = outputs["choices"][0]["text"].strip()
            
            if not response:
                return FALLBACK_NO_CONTEXT.get(language, FALLBACK_NO_CONTEXT["en"])

            return response

        except Exception as e:
            sys_logger.error(f"LLM generation failed: {e}", exc_info=True)
            return FALLBACK_NO_CONTEXT.get(language, FALLBACK_NO_CONTEXT["en"])
import torch
from typing import Optional
from transformers import pipeline
from ..shared.app_logger import sys_logger

class LocalLLM:
    def __init__(self, model_name: str = "bigscience/bloomz-560m"):
        self.model = None
        self.model_name = model_name
        sys_logger.info(f"Initializing LocalLLM with model: '{self.model_name}'...")
        try:
            device = 0 if torch.cuda.is_available() else -1
            device_name = "GPU" if device == 0 else "CPU"
            sys_logger.info(f"Attempting to load model on {device_name}...")
            self.model = pipeline("text-generation", model=self.model_name, device=device)
            sys_logger.info(f"LocalLLM model '{self.model_name}' loaded successfully onto {device_name}.")
        except Exception as e:
            sys_logger.critical(f"Failed to load local LLM model '{self.model_name}'. Error: {e}", exc_info=True)
            self.model = None

    def generate_response(self, context: str, user_query: str) -> str:
        if not self.model:
            return "I'm sorry, but I'm currently unable to process your request."

        prompt = f"""Based on the following context, answer the user's question.

Context:
---
{context}
---
User's Question: {user_query}
Assistant:"""
        
        try:
            sequences = self.model(
                prompt,
                max_new_tokens=256,
                num_return_sequences=1,
                do_sample=True,
                temperature=0.7,
                top_p=0.9
            )
            generated_text = sequences[0]['generated_text']
            response = generated_text[len(prompt):].strip()
            return response
        except Exception as e:
            sys_logger.error(f"An error occurred during LLM response generation: {e}", exc_info=True)
            return "I encountered a problem while thinking of a response."

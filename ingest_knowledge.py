# =====================================================================
# Project: Multilingual AI Assistant
# Author: Saffa SERAJ
# Description: A script to read source documents and ingest them into the vector database.
# Date: 2024-11-25
# =====================================================================

import os
import sys
import json

# Add the project root to the Python path to allow imports from 'src'
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, PROJECT_ROOT)

from src.core.knowledge_base import KnowledgeBase

# --- Configuration ---
SOURCE_DIRECTORY = "data/knowledge_base_source"

def get_lang_from_filename(filename: str) -> str:
    """Extracts language code from filename (e.g., 'faq_fa.json' -> 'fa')."""
    try:
        base_name = filename.split('.')[0]
        lang_code = base_name.split('_')[-1]
        if len(lang_code) == 2 or len(lang_code) == 5: # e.g., 'fa', 'es-mx'
            return lang_code
    except IndexError:
        pass
    return 'en' # Default to English if no language code is found

def ingest_data():
    """
    Reads all supported files, extracts language from filename, and ingests
    them into the ChromaDB knowledge base with language metadata.
    """
    print("--- Starting Knowledge Ingestion ---")
    
    kb = KnowledgeBase()
    
    if not os.path.exists(SOURCE_DIRECTORY):
        print(f"Error: Source directory not found at '{SOURCE_DIRECTORY}'")
        return

    ingested_count = 0
    for filename in os.listdir(SOURCE_DIRECTORY):
        file_path = os.path.join(SOURCE_DIRECTORY, filename)
        
        if not os.path.isfile(file_path):
            continue

        # Extract language from filename
        lang = get_lang_from_filename(filename)
        print(f"Processing '{filename}' for language '{lang}'...")

        try:
            if filename.endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item in data:
                        doc_text = f"Question: {item.get('question', '')}\nAnswer: {item.get('answer', '')}"
                        if item.get('question'):
                            kb.add_document(text=doc_text, metadata={"source": filename, "lang": lang})
                            ingested_count += 1
            
            elif filename.endswith(('.txt', '.md')):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if content.strip():
                        kb.add_document(text=content, metadata={"source": filename, "lang": lang})
                        ingested_count += 1
                    else:
                        print(f"Skipping empty file: {filename}")

        except Exception as e:
            print(f"Failed to process file {filename}. Error: {e}")
    
    print("\n--- Knowledge Ingestion Complete ---")
    print(f"Successfully ingested {ingested_count} documents.")

if __name__ == "__main__":
    ingest_data()

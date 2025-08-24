# =====================================================================
# Project: Multilingual AI Assistant
# Author: Saffa SERAJ
# Description: Unified ingestion script for reading, validating,
#               chunnking, and ingesting KnowledgeBase
#              source documents into the ChromaDB vector database.
#              Supports JSON, TXT, and Markdown files with multilingual metadata.
# Date: 2024-11-25
# =====================================================================

import os
import sys
import json
import gc
import time

# Add the project root to the Python path to allow imports from 'src'
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, PROJECT_ROOT)

from src.core.knowledge_base import KnowledgeBase
from src.shared.app_logger import sys_logger

# --- Database Path Configuration ---
SOURCE_DIRECTORY = os.path.join(PROJECT_ROOT, "data", "knowledge_base_source")
DB_DIRECTORY = os.path.join(PROJECT_ROOT, "data", "vector_db")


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

def _chunk_text(text: str, chunk_size: int = 1200, overlap: int = 150):
    text = text.strip()
    if not text:
        return []
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(n, start + chunk_size)
        chunks.append(text[start:end])
        if end == n:
            break
        start = end - overlap
        if start < 0:
            start = 0
    return chunks

def ingest_data():
    """
    Reads all supported files, validates their structure, extracts language
    from filename, and ingests them into the ChromaDB knowledge base,
    preventing duplicates and logging results.
    """
    sys_logger.info("--- Starting Knowledge Ingestion... ---")

    # Ensure database directory exists
    os.makedirs(DB_DIRECTORY, exist_ok=True)
    kb = KnowledgeBase(db_path=DB_DIRECTORY)

    if not os.path.exists(SOURCE_DIRECTORY):
        sys_logger.error(f"Source directory not found at '{SOURCE_DIRECTORY}'")
        return

    ingested_count = 0
    failed = []

    for filename in os.listdir(SOURCE_DIRECTORY):
        file_path = os.path.join(SOURCE_DIRECTORY, filename)
        if not os.path.isfile(file_path):
            continue

        # Extract language from filename
        lang = get_lang_from_filename(filename)
        sys_logger.info(f"Processing '{filename}' for language '{lang}'...")

        try:
            if filename.endswith(".json"):
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                    # Basic schema validation
                    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
                        raise ValueError("JSON root must be a list of objects.")

                for idx, item in enumerate(data):
                    if not isinstance(item, dict) or "question" not in item or "answer" not in item:
                        raise ValueError(f"Invalid JSON item at index {idx}. Expecting dict with 'question' and 'answer'.")

                    doc_text = f"Question: {item['question']}\nAnswer: {item['answer']}"
                    kb.add_or_update_document(
                        text=doc_text,
                        metadata={"source": filename, "lang": lang}
                    )
                    ingested_count += 1

                    if ingested_count % 20 == 0:
                        # progress heartbeat
                        try:
                            print(f"[PROGRESS] collection.count() = {kb.collection.count()}")
                        except Exception:
                            pass

            elif filename.endswith((".txt", ".md")):
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                chunks = _chunk_text(content, chunk_size=1400, overlap=120)
                if not chunks:
                    print(f"[SKIP] Empty text file: {filename}")
                    continue

                for i, ch in enumerate(chunks):
                    kb.add_or_update_document(
                        text=ch,
                        metadata={"source": filename, "lang": lang, "chunk": i}
                    )
                    ingested_count += 1

                print(f"[INFO] {len(chunks)} chunks ingested from {filename}")

            else:
                print(f"[SKIP] Unsupported file type: {filename}")

        except Exception as e:
            print(f"[FAILED] {filename} -> {e}")
            failed.append(filename)

    print("\n--- Knowledge Ingestion Complete ---")
    print(f"[SUMMARY] Ingested docs (attempted): {ingested_count}")
    try:
        total = kb.collection.count()
        print(f"[SUMMARY] Collection total count: {total}")
        if total == 0:
            print("[ALERT] Collection is still empty! Check JSON format, paths, or write permissions.")
    except Exception as e:
        print(f"[WARN] Could not read collection count: {e}")

    if failed:
        print("[FAILED FILES]")
        for f in failed:
            print(f" - {f}")
    del kb
    sys_logger.info("KnowledgeBase object deleted.")
    gc.collect()
    
    # 2. ADD A SMALL DELAY to allow background processes to finish writing to disk.
    sys_logger.info("Waiting for 10 seconds to ensure persistence...")
    time.sleep(10)
    sys_logger.info("Persistence wait finished.")

if __name__ == "__main__":
    ingest_data()

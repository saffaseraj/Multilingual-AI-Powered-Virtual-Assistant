# =====================================================================
# Project: Multilingual AI Assistant
# Author: Saffa SERAJ
# Description: Updated ingestion script for new KnowledgeBase API
# Date: 2025-08-23
# =====================================================================

import chromadb
import hashlib
from typing import Optional, List, Dict
from ..shared.app_logger import sys_logger
from chromadb.utils import embedding_functions

class KnowledgeBase:
    def __init__(self, db_path: str = "./data/vector_db"):
        # This now connects to the running ChromaDB server
        self.client = chromadb.HttpClient(host='localhost', port=8000)
        
        # We still need to define the embedding function for get_or_create
        embedding_model_name = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
        embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=embedding_model_name
        )

        # get_or_create_collection works perfectly fine with HttpClient
        self.collection = self.client.get_or_create_collection(
            name="bot_knowledge",
            embedding_function=embedding_function
        )
        
        sys_logger.info(f"KnowledgeBase connected. Collection '{self.collection.name}' has {self.collection.count()} documents.")

    def add_or_update_document(self, text: str, metadata: Optional[Dict] = None, doc_id: Optional[str] = None):
        """
        Adds a new document or updates an existing one based on its ID (upsert).
        This prevents duplicate entries when re-running the ingestion script.

        Args:
            text (str): The content of the document.
            metadata (dict, optional): Metadata associated with the document.
            doc_id (str, optional): A unique ID for the document. If not provided,
                                    it's generated from a hash of the text.
        """
        if not doc_id:
            doc_id = hashlib.md5(text.encode()).hexdigest()

        # Use upsert to add new documents or update existing ones
        self.collection.upsert(
            documents=[text],
            metadatas=[metadata or {}],
            ids=[doc_id]
        )
        # The print statement is now more generic to reflect both adding and updating
        print(f"Processed document with ID: {doc_id} and metadata: {metadata}")

    def search(self, query: str, n_results: int = 3, language: str = 'en') -> List[str]:
        """
        Searches the knowledge base, filtering by language.
        """
        if not query:
            return []
        
        sys_logger.debug(f"Searching for query: '{query}' with language filter: '{language}'")
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where={"lang": language}
            )
            retrieved_docs = results.get('documents', [[]])[0]
            sys_logger.debug(f"Found {len(retrieved_docs)} documents matching the query.")
            return retrieved_docs
        except Exception as e:
            sys_logger.error(f"An error occurred during knowledge base search: {e}", exc_info=True)
            return []
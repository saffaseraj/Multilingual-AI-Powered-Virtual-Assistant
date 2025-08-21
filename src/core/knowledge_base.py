import chromadb
import hashlib
from typing import Optional, List, Dict

class KnowledgeBase:
    def __init__(self, db_path: str = "./data/vector_db"):
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection = self.client.get_or_create_collection(name="bot_knowledge")

    def add_document(self, text: str, metadata: Optional[Dict] = None, doc_id: Optional[str] = None):
        if not doc_id:
            doc_id = hashlib.md5(text.encode()).hexdigest()

        self.collection.add(
            documents=[text],
            metadatas=[metadata or {}],
            ids=[doc_id]
        )
        print(f"Successfully added document with ID: {doc_id}")

    def search(self, query: str, n_results: int = 3, language: str = 'en') -> List[str]:
        """
        Searches the knowledge base for documents relevant to the query.
        """
        if not query:
            return []
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where={"lang": language}
            )
            return results.get('documents', [[]])[0]
        except Exception as e:
            print(f"An error occurred during knowledge base search: {e}")
            return []
# tests/smoke_rag_test.py
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__) + "/..")
sys.path.insert(0, PROJECT_ROOT)

from src.core.knowledge_base import KnowledgeBase
from src.core.local_llm import LocalLLM

DB_DIRECTORY = os.path.join(PROJECT_ROOT, "data", "vector_db")

def run_once(query: str, lang: str = "fa"):
    kb = KnowledgeBase(db_path=DB_DIRECTORY)
    ctx_docs = kb.search(query=query, n_results=3, language=lang)
    context = "\n---\n".join(ctx_docs)
    print("\n[QUERY]", query)
    print("[CTX-DOCS]", len(ctx_docs))
    print(context[:500], "...\n" if len(context) > 500 else "\n")

    llm = LocalLLM(model_name="bigscience/bloomz-560m")  # try: "google/mt5-base"
    answer = llm.generate_response(context=context, user_query=query, language=lang)
    print("[ANSWER]\n", answer)
    print("=" * 80)

if __name__ == "__main__":
    # یک پرسش فارسی و یک پرسش انگلیسی متناسب با دیتاست شما
    run_once("صلح عمری چیست؟", lang="fa")
    run_once("Is a separate money order required to pay the expedited service fee?", lang="en")

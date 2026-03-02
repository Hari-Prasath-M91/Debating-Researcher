import os
import asyncio
from openai import OpenAI
from lightrag import LightRAG, QueryParam
from lightrag.utils import EmbeddingFunc
import numpy as np

CEREBRAS_API_KEY = os.environ.get("CEREBRAS_API_KEY")
LLM_MODEL = "gpt-oss-120b"

cerebras_client = OpenAI(
    api_key=CEREBRAS_API_KEY,
    base_url="https://api.cerebras.ai/v1",
)


# --- LightRAG needs an async LLM function ---
async def cerebras_llm_func(prompt, system_prompt=None, history_messages=[], **kwargs):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    for msg in history_messages:
        messages.append(msg)
    messages.append({"role": "user", "content": prompt})

    response = cerebras_client.chat.completions.create(
        model=LLM_MODEL,
        messages=messages,
        max_tokens=16384,
    )
    content = response.choices[0].message.content
    return content or ""


# --- Embedding: local sentence-transformers model (loaded once) ---
from sentence_transformers import SentenceTransformer
_embed_model = SentenceTransformer("all-MiniLM-L6-v2")

async def simple_embedding_func(texts: list[str]) -> np.ndarray:
    """Embed texts using the cached SentenceTransformer model."""
    embeddings = _embed_model.encode(texts)
    return np.array(embeddings)


import threading

# --- Dedicated event loop in a background thread ---
# All LightRAG async operations run on this SINGLE loop so that
# internal asyncio.Lock objects always stay on the same loop.
_loop = asyncio.new_event_loop()
_thread = threading.Thread(target=_loop.run_forever, daemon=True)
_thread.start()


def _run_async(coro):
    """Submit a coroutine to the dedicated background loop and wait for the result."""
    future = asyncio.run_coroutine_threadsafe(coro, _loop)
    return future.result()  # blocks until done


def build_rag(working_dir="./rag_storage"):
    """Build and return a LightRAG instance backed by Groq."""
    os.makedirs(working_dir, exist_ok=True)

    rag = LightRAG(
        working_dir=working_dir,
        llm_model_func=cerebras_llm_func,
        chunk_token_size=800,            # smaller chunks = fewer tokens per extraction call
        embedding_func=EmbeddingFunc(
            embedding_dim=384,           # matches all-MiniLM-L6-v2
            max_token_size=512,
            func=simple_embedding_func,
        ),
    )
    # Required by lightrag-hku >= 1.4.x
    _run_async(rag.initialize_storages())
    return rag


def ingest_documents(rag: LightRAG, docs_folder="./documents"):
    """Read all .txt and .pdf files from documents/ and ingest into LightRAG."""
    texts = []
    for filename in os.listdir(docs_folder):
        filepath = os.path.join(docs_folder, filename)
        if filename.endswith(".txt"):
            with open(filepath, "r", encoding="utf-8") as f:
                texts.append(f.read())
            print(f"  Loaded: {filename}")
        elif filename.endswith(".pdf"):
            from PyPDF2 import PdfReader
            reader = PdfReader(filepath)
            pdf_text = "\n".join(page.extract_text() or "" for page in reader.pages)
            if pdf_text.strip():
                texts.append(pdf_text)
            print(f"  Loaded: {filename} ({len(reader.pages)} pages)")

    if not texts:
        print("No .txt or .pdf files found in documents/. Add your files and rerun.")
        return

    print(f"\nIngesting {len(texts)} document(s) into LightRAG...")
    print("This builds the knowledge graph — only needed once.\n")
    _run_async(rag.ainsert(texts))
    print("Ingestion complete. Knowledge graph built.\n")


def query_rag(rag: LightRAG, question: str) -> str:
    """Query LightRAG and return raw retrieved context for the debate agents."""
    result = _run_async(
        rag.aquery(
            question,
            param=QueryParam(
                mode="hybrid",            # combines local + global retrieval
                only_need_context=True,    # return raw context, not an LLM answer
            )
        )
    )
    return result
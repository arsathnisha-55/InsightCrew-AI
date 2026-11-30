import os
import json
import math
from typing import Dict, Any, List
from pypdf import PdfReader

from src.llm_engine import generate_response, get_embedding

VECTOR_STORE_PATH = "data/vector_store.json"


def chunk_text(text: str, chunk_size: int = 400, overlap: int = 60) -> List[str]:
    """Split text into overlapping chunks so context is preserved across boundaries."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end].strip())
        start += chunk_size - overlap
    return [c for c in chunks if c]


def load_documents(data_dir: str = "data") -> List[Dict[str, str]]:
    """Read all .pdf and .txt files in data/ and return text chunks with source metadata."""
    records = []
    for filename in os.listdir(data_dir):
        filepath = os.path.join(data_dir, filename)
        full_text = ""

        if filename.lower().endswith(".pdf"):
            reader = PdfReader(filepath)
            full_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        elif filename.lower().endswith(".txt"):
            with open(filepath, "r", encoding="utf-8") as f:
                full_text = f.read()
        else:
            continue

        for chunk in chunk_text(full_text):
            records.append({"source": filename, "text": chunk})
    return records


def build_or_load_index(data_dir: str = "data", force_rebuild: bool = False) -> List[Dict[str, Any]]:
    """Build local JSON vector index with Ollama embeddings or load existing one."""
    if os.path.exists(VECTOR_STORE_PATH) and not force_rebuild:
        with open(VECTOR_STORE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    records = load_documents(data_dir)
    if not records:
        raise FileNotFoundError(f"No .pdf or .txt files found in '{data_dir}'.")

    for rec in records:
        rec["embedding"] = get_embedding(rec["text"])

    with open(VECTOR_STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f)
    return records


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Compute exact cosine similarity between two vectors using pure Python math."""
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    denom = norm_a * norm_b
    return dot / denom if denom != 0 else 0.0


def query_rag(question: str, k: int = 3) -> Dict[str, Any]:
    """Retrieve top-k most relevant policy chunks and generate a grounded answer."""
    index = build_or_load_index()
    q_vec = get_embedding(question)

    scored = []
    for item in index:
        score = cosine_similarity(q_vec, item["embedding"])
        scored.append((score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = [item for _, item in scored[:k]]

    context_blocks = [
        f"[Chunk {i} | Source: {c['source']}]\n{c['text']}"
        for i, c in enumerate(top_chunks, 1)
    ]
    context_text = "\n\n".join(context_blocks)

    system_prompt = (
        "You are a strict corporate policy analyst. Answer the user's question ONLY using "
        "the provided context chunks. Do not invent facts or use outside knowledge. "
        "If the answer is not explicitly in the context, reply: 'Not found in company documents.'"
    )
    user_prompt = f"Context:\n{context_text}\n\nQuestion: {question}"

    llm_res = generate_response(user_prompt, system_prompt=system_prompt, temperature=0.0)
    return {
        "answer": llm_res["content"],
        "sources": [c["text"] for c in top_chunks],
        "tokens": llm_res["prompt_tokens"] + llm_res["completion_tokens"],
    }
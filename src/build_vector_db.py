"""Phase 3: Embed placement chunks using FastEmbed (BAAI/bge-small-en-v1.5 ONNX) and store in ChromaDB."""

from __future__ import annotations

import json
from pathlib import Path
import time
import chromadb
from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"
COLLECTION_NAME = "placetrends_placements"


def load_chunks(jsonl_path: Path) -> list[dict]:
    chunks: list[dict] = []
    with jsonl_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                chunks.append(json.loads(line))
    return chunks


def sanitize_metadata(meta: dict) -> dict:
    """Ensure all metadata values are ChromaDB-compatible primitives (str, int, float, bool)."""
    clean: dict[str, str | int | float | bool] = {}
    for k, v in meta.items():
        if v is None:
            clean[k] = ""
        elif isinstance(v, (str, int, float, bool)):
            clean[k] = v
        else:
            clean[k] = str(v)
    return clean


def build_chroma_db(chunks_path: Path, chroma_dir: Path, reset: bool = True) -> int:
    t0 = time.perf_counter()
    chunks = load_chunks(chunks_path)
    print(f"Loaded {len(chunks)} chunks from {chunks_path}", flush=True)

    print(f"Loading FastEmbed model '{MODEL_NAME}' (ONNX CPU)...", flush=True)
    embedder = TextEmbedding(model_name=MODEL_NAME)

    texts = [c["text"] for c in chunks]
    ids = [c["chunk_id"] for c in chunks]
    metadatas = [sanitize_metadata(c["metadata"]) for c in chunks]

    print("Generating embeddings...", flush=True)
    embeddings = [vec.tolist() for vec in embedder.embed(texts, batch_size=64)]

    chroma_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(chroma_dir))

    if reset:
        existing = [col.name for col in client.list_collections()]
        if COLLECTION_NAME in existing:
            client.delete_collection(name=COLLECTION_NAME)

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine", "embedding_model": MODEL_NAME},
    )

    batch_size = 200
    for start in range(0, len(chunks), batch_size):
        end = start + batch_size
        collection.add(
            ids=ids[start:end],
            embeddings=embeddings[start:end],
            documents=texts[start:end],
            metadatas=metadatas[start:end],
        )

    count = collection.count()
    elapsed = time.perf_counter() - t0
    print(f"Stored {count} vectors in ChromaDB at {chroma_dir} in {elapsed:.2f}s", flush=True)
    return count


def search_chroma(chroma_dir: Path, query: str, n_results: int = 5, where: dict | None = None) -> dict:
    embedder = TextEmbedding(model_name=MODEL_NAME)
    query_vec = next(embedder.embed([query])).tolist()
    client = chromadb.PersistentClient(path=str(chroma_dir))
    collection = client.get_collection(name=COLLECTION_NAME)
    return collection.query(
        query_embeddings=[query_vec],
        n_results=n_results,
        where=where,
        include=["documents", "metadatas", "distances"],
    )


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    chunks_file = base / "data" / "processed" / "placement_chunks.jsonl"
    chroma_path = base / "data" / "chroma"

    total = build_chroma_db(chunks_file, chroma_path, reset=True)
    print(f"\nVerified ChromaDB collection count: {total}")

    print("\n--- Test Query 1 (Placement Query with Metadata Filter: academic_year='2024–25') ---")
    res1 = search_chroma(
        chroma_path,
        query="Which company recruited the most students in 2024-25?",
        n_results=3,
        where={"academic_year": "2024–25"},
    )
    for i, (doc, meta, dist) in enumerate(zip(res1["documents"][0], res1["metadatas"][0], res1["distances"][0]), start=1):
        print(f"[{i}] dist={dist:.4f} | type={meta.get('chunk_type')} | year={meta.get('academic_year')} | branch={meta.get('branch')} | company={meta.get('company_name')}")
        print(f"    {doc.splitlines()[0]}")

    print("\n--- Test Query 2 ('family thriller' - Off-Topic Query Check) ---")
    res2 = search_chroma(chroma_path, query="family thriller", n_results=3)
    for i, (doc, meta, dist) in enumerate(zip(res2["documents"][0], res2["metadatas"][0], res2["distances"][0]), start=1):
        print(f"[{i}] dist={dist:.4f} | type={meta.get('chunk_type')} | company={meta.get('company_name')}")
        print(f"    {doc.splitlines()[0]}")

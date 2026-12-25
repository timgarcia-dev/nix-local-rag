import sys
from pathlib import Path
import chromadb
import ollama

EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "llama3.2:3b"
DB_PATH = "./chroma_db"

client = chromadb.PersistentClient(path=DB_PATH)
collection = client.get_or_create_collection(name="notes")

def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start : start + size])
        start += size - overlap
    return chunks

def index_folder(folder: str) -> None:
    files = list(Path(folder).rglob("*.md")) + list(Path(folder).rglob("*.txt"))
    if not files:
        print(f"No .md or .txt files found in {folder}")
        return

    count = 0
    for file_path in files:
        content = file_path.read_text(encoding="utf-8", errors="ignore").strip()
        if not content:
            continue
        for i, chunk in enumerate(chunk_text(content)):
            doc_id = f"{file_path}:{i}"
            emb = ollama.embed(model=EMBED_MODEL, input=chunk)["embeddings"][0]
            collection.upsert(
                ids=[doc_id],
                embeddings=[emb],
                documents=[chunk],
                metadatas=[{"source": str(file_path)}],
            )
            count += 1
    print(f"Indexed {count} chunks from {len(files)} file(s).")

def ask_question(question: str) -> None:
    q_emb = ollama.embed(model=EMBED_MODEL, input=question)["embeddings"][0]
    results = collection.query(query_embeddings=[q_emb], n_results=3)

    docs = results["documents"][0] if results["documents"] else []
    sources = {m["source"] for m in results["metadatas"][0]} if results["metadatas"] else set()

    if not docs:
        print("No indexed notes found. Run: uv run rag.py index <folder>")
        return

    context = "\n\n---\n\n".join(docs)
    prompt = (
        "Answer the question concisely using ONLY the context below.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )

    response = ollama.chat(
        model=CHAT_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    print("\n" + response["message"]["content"].strip())
    print(f"\nSources: {', '.join(sorted(sources))}")

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in {"index", "ask"}:
        print("Usage:\n  uv run rag.py index <folder>\n  uv run rag.py ask \"<question>\"")
        sys.exit(1)

    if sys.argv[1] == "index":
        index_folder(sys.argv[2])
    else:
        ask_question(" ".join(sys.argv[2:]))

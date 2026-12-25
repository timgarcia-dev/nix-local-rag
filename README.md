# nix-local-rag

A reproducible, headless local RAG (Retrieval-Augmented Generation) pipeline running inside an `aarch64` **NixOS** sandbox on **OrbStack**, powered by **Nix Flakes**, **`direnv`**, **`uv`**, and **Ollama**.

## Architecture

- **Host:** macOS (Apple Silicon) running [OrbStack](https://orbstack.dev)
- **Guest VM:** Lightweight `aarch64-linux` NixOS instance (`nixbox`)
- **Environment Management:** Declarative per-project dev shell via `flake.nix` + `direnv`
- **Vector Store & LLM:** Local embeddings (`nomic-embed-text`) + ChromaDB + `llama3.2:3b` via [Ollama](https://ollama.com)

## Quick Start

### 1. Enter the Dev Shell
```bash
direnv allow
```

### 2. Start Ollama & Pull Models
```bash
ollama serve &
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```
*(Optional: To use your Mac's M1 Metal GPU instead of VM CPU, run `export OLLAMA_HOST=http://orb.internal`.)*

### 3. Index Notes & Query
```bash
uv run rag.py index ./notes
uv run rag.py ask "What are my NixOS setup steps?"
```

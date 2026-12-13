"""Búsqueda semántica en el índice del proyecto.

Uso:  poetry run python rag/search.py "dónde se valida la geocerca"
"""
import sys
from pathlib import Path
from typing import Literal

import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

ROOT = Path(__file__).resolve().parent.parent
COLLECTION = "asistencia_ollama"
EF = OllamaEmbeddingFunction(url="http://localhost:11434", model_name="nomic-embed-text")


def search(query: str, n: int = 3, kind: Literal["python", "markdown", "sql"] | None = None) -> list[dict]:
    """Busca fragmentos, opcionalmente limitados a código, documentación o SQL."""
    client = chromadb.PersistentClient(path=str(ROOT / ".chroma"))
    try:
        col = client.get_collection(COLLECTION, embedding_function=EF)
    except Exception as e:  # la colección no existe todavía
        raise RuntimeError("No hay índice. Ejecuta: poetry run python rag/index.py") from e
    arguments = {"query_texts": [query], "n_results": n}
    if kind is not None:
        arguments["where"] = {"kind": kind}
    r = col.query(**arguments)
    return [{**meta, "distance": round(dist, 3), "fragment": doc}
            for meta, dist, doc in zip(r["metadatas"][0], r["distances"][0], r["documents"][0])]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Uso: poetry run python rag/search.py "tu pregunta"')
    for h in search(" ".join(sys.argv[1:])):
        print(f"{h['distance']:.3f}  {h['path']}:{h['start']}-{h['end']}  ({h['name']})")

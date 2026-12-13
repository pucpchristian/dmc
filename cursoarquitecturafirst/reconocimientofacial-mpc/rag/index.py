"""Indexa el código, la documentación y los requerimientos en Chroma (RAG para código).

Estrategia de fragmentación (chunking):
  - .py  → un fragmento por función o clase de primer nivel (usando ast).
  - .md  → un fragmento por sección (encabezados #, ##, ###) y, en el catálogo de reglas,
           uno por regla de negocio (**RN-…**) para que cada RN se pueda citar sola.
  - .sql → un fragmento por CREATE TABLE / TRIGGER.
Cada fragmento guarda metadatos: ruta, tipo, nombre y líneas, para citar la fuente.

Uso:  poetry run python rag/index.py
      poetry run python rag/index.py --incremental -- app/attendance.py
"""
import argparse
import ast
import re
import sys
from pathlib import Path

import chromadb
from chromadb.utils.embedding_functions import OllamaEmbeddingFunction

ROOT = Path(__file__).resolve().parent.parent
IGNORE = {".venv", ".git", "data", ".chroma", "logs", "__pycache__", ".pytest_cache", ".ruff_cache"}
SUFFIXES = {".py", ".md", ".sql"}
COLLECTION = "asistencia_ollama"
EF = OllamaEmbeddingFunction(url="http://localhost:11434", model_name="nomic-embed-text")
SQL_BLOCK = re.compile(r"CREATE (?:TABLE|TRIGGER) IF NOT EXISTS (\w+).*?(?:\);|END;)", re.DOTALL)


def python_chunks(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    chunks = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = node.decorator_list[0].lineno if node.decorator_list else node.lineno
            chunks.append({"text": "\n".join(lines[start - 1: node.end_lineno]), "name": node.name,
                           "kind": "python", "start": start, "end": node.end_lineno})
    if not chunks and text.strip():  # archivo sin funciones: se indexa completo
        chunks.append({"text": text, "name": path.stem, "kind": "python", "start": 1, "end": len(lines)})
    return chunks


def markdown_chunks(path: Path) -> list[dict]:
    lines = path.read_text(encoding="utf-8").splitlines()
    cuts = [i for i, line in enumerate(lines) if re.match(r"^(#{1,3} |\*\*RN-\d)", line)] or [0]
    if cuts[0] != 0:
        cuts.insert(0, 0)
    chunks = []
    for a, b in zip(cuts, cuts[1:] + [len(lines)]):
        block = "\n".join(lines[a:b]).strip()
        if block:
            title = lines[a].lstrip("# ").split("|")[0].strip(" *") or path.stem
            chunks.append({"text": block, "name": title, "kind": "markdown", "start": a + 1, "end": b})
    return chunks


def sql_chunks(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    chunks = []
    for m in SQL_BLOCK.finditer(text):
        start = text[: m.start()].count("\n") + 1
        chunks.append({"text": m.group(0), "name": m.group(1), "kind": "sql",
                       "start": start, "end": start + m.group(0).count("\n")})
    return chunks


CHUNKERS = {".py": python_chunks, ".md": markdown_chunks, ".sql": sql_chunks}


def file_chunks(path: Path) -> list[dict]:
    """Fragmenta un archivo y completa su ruta relativa."""
    chunks = CHUNKERS[path.suffix](path) if path.suffix in CHUNKERS else []
    for chunk in chunks:
        chunk["path"] = path.relative_to(ROOT).as_posix()
    return chunks


def walk() -> list[dict]:
    chunks = []
    for path in sorted(ROOT.rglob("*")):
        if IGNORE & set(path.relative_to(ROOT).parts) or not path.is_file():
            continue
        chunks.extend(file_chunks(path))
    return chunks


def _add(col, chunks: list[dict]) -> None:
    col.add(
        ids=[f"{c['path']}:{c['start']}" for c in chunks],
        documents=[f"# {c['path']} · {c['name']}\n{c['text']}" for c in chunks],
        metadatas=[{k: c[k] for k in ("path", "name", "kind", "start", "end")} for c in chunks],
    )


def index() -> int:
    chunks = walk()
    assert chunks, "No se encontraron archivos .py, .md ni .sql para indexar"
    client = chromadb.PersistentClient(path=str(ROOT / ".chroma"))
    # Reindexado completo: borra y vuelve a crear (simple y sin fragmentos huérfanos)
    if COLLECTION in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION)
    col = client.create_collection(COLLECTION, embedding_function=EF, metadata={"hnsw:space": "cosine"})
    _add(col, chunks)
    return len(chunks)


def index_incremental(paths: list[str]) -> int:
    """Reemplaza en Chroma solo los fragmentos de las rutas indicadas."""
    client = chromadb.PersistentClient(path=str(ROOT / ".chroma"))
    if COLLECTION not in [c.name for c in client.list_collections()]:
        return index()
    col = client.get_collection(COLLECTION, embedding_function=EF)
    chunks, done = [], set()
    for relative in paths:
        path = (ROOT / relative).resolve()
        if not path.is_relative_to(ROOT) or path.suffix not in SUFFIXES:
            continue
        relative = path.relative_to(ROOT).as_posix()
        if relative in done or IGNORE & set(Path(relative).parts):
            continue
        done.add(relative)
        col.delete(where={"path": relative})
        if path.is_file():
            chunks.extend(file_chunks(path))
    if chunks:
        _add(col, chunks)
    return len(chunks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Indexa el código y la documentación del proyecto.")
    parser.add_argument("--incremental", action="store_true", help="actualiza solo las rutas indicadas")
    parser.add_argument("paths", nargs="*", help="rutas relativas que se actualizarán")
    args = parser.parse_args()
    if args.incremental:
        if not args.paths:
            parser.error("--incremental requiere al menos una ruta")
        amount, action = index_incremental(args.paths), "actualizados"
    else:
        amount, action = index(), "indexados"
    print(f"{amount} fragmentos {action} en .chroma/ (colección '{COLLECTION}')", file=sys.stderr)

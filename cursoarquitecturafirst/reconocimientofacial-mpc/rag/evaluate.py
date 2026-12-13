"""Evalúa la recuperación de archivos del buscador semántico del proyecto.

Uso:  poetry run python rag/evaluate.py
      poetry run python rag/evaluate.py --minimum 0.5   (falla si acierto@3 total es menor)
"""
import argparse
from collections.abc import Callable, Iterable

CASES = [
    ("¿Dónde se calcula la distancia Haversine y el epsilon de la geocerca?", "es", "app/geofence.py"),
    ("¿Cómo se valida la prueba de vida y el fraude al marcar asistencia?", "es", "app/attendance.py"),
    ("¿Cómo se revoca la clave AES-256 en una cancelación ARCO?", "es", "app/compliance.py"),
    ("¿Qué dice la regla de negocio de idempotencia de marcaciones offline?", "es",
     "docs/requerimientos/03-reglas-de-negocio.md"),
    ("How are dashboard session tokens signed and verified?", "en", "app/security.py"),
    ("Where is the immutable audit log table defined?", "en", "db/schema.sql"),
    ("How does the ZKTeco ADMS push endpoint apply rate limits?", "en", "app/zkteco.py"),
]
K = 3


def position(paths: Iterable[str], expected: str) -> int | None:
    """Devuelve la posición (basada en 1) de la ruta esperada, si aparece."""
    for i, path in enumerate(paths, start=1):
        if path == expected:
            return i
    return None


def metrics(positions: list[int | None], k: int = K) -> dict:
    """Calcula aciertos y rango recíproco medio para una lista de posiciones."""
    if not positions:
        raise ValueError("No se pueden calcular métricas: la lista de posiciones está vacía.")
    return {
        "cases": len(positions),
        "hit@1": sum(p == 1 for p in positions) / len(positions),
        f"hit@{k}": sum(p is not None and p <= k for p in positions) / len(positions),
        "mrr": sum(1 / p if p is not None else 0 for p in positions) / len(positions),
    }


def evaluate(cases=CASES, k: int = K, searcher: Callable | None = None) -> dict:
    """Ejecuta los casos contra un buscador y resume métricas globales y por idioma."""
    if searcher is None:
        from rag.search import search
        searcher = search
    rows = []
    for question, language, expected in cases:
        paths = list(dict.fromkeys(r["path"] for r in searcher(question, n=k)))
        rows.append({"question": question, "language": language, "expected": expected,
                     "top": paths[:k], "position": position(paths, expected)})
    summary = {"total": metrics([r["position"] for r in rows], k)}
    for language in dict.fromkeys(r["language"] for r in rows):
        summary[language] = metrics([r["position"] for r in rows if r["language"] == language], k)
    return {"rows": rows, "summary": summary}


def main() -> None:
    parser = argparse.ArgumentParser(description="Evalúa el buscador RAG del proyecto.")
    parser.add_argument("--minimum", type=float, default=None,
                        help="mínimo requerido para acierto@3 total (por ejemplo, 0.5)")
    args = parser.parse_args()
    result = evaluate()
    print(f"{'Pos.':<5} {'Idioma':<7} {'Esperado':<45} Pregunta")
    print("-" * 110)
    for row in result["rows"]:
        pos = str(row["position"]) if row["position"] is not None else "-"
        print(f"{pos:<5} {row['language']:<7} {row['expected']:<45} {row['question']}")
    print("\nResumen")
    for group, m in result["summary"].items():
        print(f"{group}: {m['cases']} casos | acierto@1 {m['hit@1']:.1%} | acierto@{K} {m[f'hit@{K}']:.1%}"
              f" | mrr {m['mrr']:.1%}")
    if args.minimum is not None and result["summary"]["total"][f"hit@{K}"] < args.minimum:
        raise SystemExit(1)


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    main()

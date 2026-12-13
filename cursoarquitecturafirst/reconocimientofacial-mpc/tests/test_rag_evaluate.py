"""Pruebas de las métricas del evaluador RAG con un buscador falso (no requiere Chroma ni Ollama)."""
import pytest

from rag.evaluate import evaluate, metrics, position


def test_posicion_basada_en_1():
    assert position(["a", "b", "c"], "b") == 2
    assert position(["a"], "z") is None


def test_metricas():
    m = metrics([1, 3, None, 2], k=3)
    assert m["hit@1"] == 0.25 and m["hit@3"] == 0.75
    assert m["mrr"] == pytest.approx((1 + 1 / 3 + 0 + 1 / 2) / 4)
    with pytest.raises(ValueError):
        metrics([])


def test_evaluar_con_buscador_falso():
    cases = [("geocerca", "es", "app/geofence.py"), ("audit", "en", "db/schema.sql")]

    def searcher(question, n):
        return [{"path": "app/geofence.py"}, {"path": "app/geofence.py"}, {"path": "db/schema.sql"}]

    result = evaluate(cases, k=3, searcher=searcher)
    assert [r["position"] for r in result["rows"]] == [1, 2]
    assert result["summary"]["total"]["hit@3"] == 1.0

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ.pop("ANTHROPIC_API_KEY", None)

import numpy as np
from app import app
from rag.quantico import grover, swap_test


def test_classico_encontra_joao_3_16():
    c = app.test_client()
    d = c.post("/api/classico", json={"pergunta": "Deus amou o mundo e deu seu Filho unigênito"}).get_json()
    assert d["resultados"][0]["referencia"] == "João 3:16"


def test_filtro_testamento():
    d = app.test_client().post("/api/classico", json={"pergunta": "amor", "testamento": "AT", "k": 10}).get_json()
    assert all(v["testamento"] == "AT" for v in d["resultados"])


def test_quantico_responde():
    d = app.test_client().post("/api/quantico", json={"pergunta": "O Senhor é o meu pastor"}).get_json()
    assert d["resultados"] and d["grover"]["prob_sucesso"] > d["grover"]["prob_classica"]


def test_grover_amplifica():
    g = grover(3, [5])
    assert g["prob_sucesso"] > 0.9


def test_swap_test_estima_fidelidade():
    est = swap_test(np.array([0.0, 0.5, 1.0]), 100_000, np.random.default_rng(0))
    assert np.allclose(est, [0, 0.5, 1.0], atol=0.02)


def test_pergunta_vazia():
    assert app.test_client().post("/api/classico", json={"pergunta": ""}).status_code == 400

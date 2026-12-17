"""RAG da Bíblia Sagrada — Dashboard Flask (Computação Clássica x Computação Quântica).
Autor: Pedro Paulo Ribeiro — www.inforpop.com
"""
import os
from collections import Counter
from flask import Flask, jsonify, render_template, request

from rag import carregar_corpus, RecuperadorClassico, RecuperadorQuantico, gerar_resposta

app = Flask(__name__)

DADOS = carregar_corpus()
VERSICULOS = DADOS["versiculos"]
CLASSICO = RecuperadorClassico(VERSICULOS)
QUANTICO = RecuperadorQuantico(CLASSICO, n_qubits=int(os.environ.get("N_QUBITS", 4)))


def _parametros():
    d = request.get_json(silent=True) or {}
    pergunta = str(d.get("pergunta", "")).strip()[:500]
    k = max(1, min(int(d.get("k", 5)), 20))
    testamento = d.get("testamento") or None
    return d, pergunta, k, testamento


@app.get("/")
def index():
    return render_template("index.html", traducao=DADOS.get("traducao", ""),
                           total=len(VERSICULOS), llm=bool(os.environ.get("ANTHROPIC_API_KEY")))


@app.post("/api/classico")
def api_classico():
    _, pergunta, k, testamento = _parametros()
    if not pergunta:
        return jsonify(erro="Digite uma pergunta."), 400
    busca = CLASSICO.buscar(pergunta, k, testamento)
    busca["resposta"] = gerar_resposta(pergunta, busca["resultados"])
    return jsonify(busca)


@app.post("/api/quantico")
def api_quantico():
    d, pergunta, k, testamento = _parametros()
    if not pergunta:
        return jsonify(erro="Digite uma pergunta."), 400
    shots = max(64, min(int(d.get("shots", 1024)), 100_000))
    busca = QUANTICO.buscar(pergunta, k, shots, testamento)
    busca["resposta"] = gerar_resposta(pergunta, busca["resultados"])
    return jsonify(busca)


@app.get("/api/estatisticas")
def api_estatisticas():
    livros = Counter(v["livro"] for v in VERSICULOS)
    testamentos = Counter(v["testamento"] for v in VERSICULOS)
    return jsonify(total=len(VERSICULOS), livros=dict(livros), testamentos=dict(testamentos),
                   vocabulario=len(CLASSICO.vetorizador.vocabulary_),
                   qubits=QUANTICO.n_qubits, variancia_lsa=round(QUANTICO.variancia, 4),
                   traducao=DADOS.get("traducao", ""))


@app.get("/saude")
def saude():
    return jsonify(status="ok", versiculos=len(VERSICULOS))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)

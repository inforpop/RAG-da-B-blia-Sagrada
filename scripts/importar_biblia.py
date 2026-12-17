"""Converte uma Bíblia completa para o formato do projeto (data/biblia_completa.json).

Formatos aceitos:
  1) CSV com colunas: livro,capitulo,versiculo,texto[,testamento]
  2) JSON aninhado: [{"name"|"abbrev": "...", "chapters": [["v1", "v2", ...], ...]}, ...]
     (os 39 primeiros livros são marcados como Antigo Testamento)

Uso:
  python scripts/importar_biblia.py minha_biblia.csv
  python scripts/importar_biblia.py minha_biblia.json --traducao "Almeida 1911 (domínio público)"
Depois, no Heroku:  heroku config:set BIBLIA_JSON=data/biblia_completa.json
Use apenas traduções de domínio público ou com licença que permita o uso.
"""
import argparse
import csv
import json
import os

LIVROS_AT = 39


def de_csv(caminho):
    with open(caminho, encoding="utf-8-sig") as f:
        linhas = list(csv.DictReader(f))
    livros = list(dict.fromkeys(l["livro"] for l in linhas))
    return [{
        "livro": l["livro"], "capitulo": int(l["capitulo"]), "versiculo": int(l["versiculo"]),
        "testamento": l.get("testamento") or ("AT" if livros.index(l["livro"]) < LIVROS_AT else "NT"),
        "texto": l["texto"].strip(),
    } for l in linhas]


def de_json(caminho):
    with open(caminho, encoding="utf-8-sig") as f:
        livros = json.load(f)
    saida = []
    for n, livro in enumerate(livros):
        nome = livro.get("name") or livro.get("nome") or livro.get("abbrev")
        for c, capitulo in enumerate(livro["chapters"], 1):
            for v, texto in enumerate(capitulo, 1):
                saida.append({"livro": nome, "capitulo": c, "versiculo": v,
                              "testamento": "AT" if n < LIVROS_AT else "NT", "texto": texto.strip()})
    return saida


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arquivo")
    p.add_argument("--traducao", default="Tradução informada pelo usuário")
    p.add_argument("--saida", default=os.path.join("data", "biblia_completa.json"))
    a = p.parse_args()
    versiculos = de_csv(a.arquivo) if a.arquivo.lower().endswith(".csv") else de_json(a.arquivo)
    with open(a.saida, "w", encoding="utf-8") as f:
        json.dump({"traducao": a.traducao, "versiculos": versiculos}, f, ensure_ascii=False)
    print(f"{len(versiculos)} versículos gravados em {a.saida}")

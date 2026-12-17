"""Carregamento e normalização do corpus bíblico."""
import json
import os
import unicodedata
import re

CAMINHO_PADRAO = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "biblia_amostra.json")

# Stopwords em português (sem acentos, pois o texto é normalizado antes)
STOPWORDS = set("""
a ao aos as ate com como da das de dela delas dele deles depois do dos e ela elas ele eles em entre era
eram essa essas esse esses esta estas este estes eu foi fomos for foram ha isso isto ja la lhe lhes mais mas
me mesmo meu meus minha minhas muito na nas nem no nos nossa nossas nosso nossos num numa o os ou para pela
pelas pelo pelos por quais qual quando que quem se sem ser seu seus so sua suas tambem te teu teus tu tua
tuas um uma umas uns vos vosso vossa vossos vossas voce voces sao esta estao pois porque assim ainda antes
qualquer sobre tem tens tendes nao sim diz dizer fala falar biblia biblica
""".split())


def normalizar(texto: str) -> str:
    """Minúsculas, sem acentos e sem pontuação — melhora a recuperação em português."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9\s]", " ", texto)


# Expansão de consulta: palavras modernas -> termos usados na tradução de Almeida
SINONIMOS = {
    "medo": "temor temas temerei temais atemorize", "ansiedade": "ansiedade inquietos inquieteis",
    "preocupacao": "inquietos inquieteis ansiedade", "felicidade": "bem aventurados gozo alegria",
    "alegria": "gozo alegria", "perdao": "perdoa perdoar perdoando perdao", "perdoar": "perdoa perdoando",
    "pecado": "pecado pecados pecadores", "oracao": "orai orareis oracao", "orar": "orai orareis",
    "salvacao": "salvacao salvos salvador", "jesus": "jesus cristo filho verbo", "familia": "pai mae filhos",
    "pais": "pai mae pais", "forca": "forca forcas fortalece esforca", "sabedoria": "sabedoria entendimento",
    "tristeza": "choram lagrima pranto consolados", "morte": "morte morto ressurreicao",
    "trabalho": "obras fazerdes", "amizade": "amigo amigos", "esperanca": "esperanca esperam",
}


def expandir_consulta(texto: str) -> str:
    termos = normalizar(texto).split()
    extra = [SINONIMOS[t] for t in termos if t in SINONIMOS]
    return " ".join([texto] + extra)


def referencia(v: dict) -> str:
    return f"{v['livro']} {v['capitulo']}:{v['versiculo']}"


def carregar_corpus(caminho: str | None = None) -> dict:
    caminho = caminho or os.environ.get("BIBLIA_JSON", CAMINHO_PADRAO)
    with open(caminho, encoding="utf-8") as f:
        dados = json.load(f)
    for i, v in enumerate(dados["versiculos"]):
        v["id"] = i
        v["referencia"] = referencia(v)
    return dados

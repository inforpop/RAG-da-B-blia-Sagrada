"""Recuperação clássica: TF-IDF (unigramas + bigramas) e similaridade do cosseno."""
import time
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

from .corpus import normalizar, STOPWORDS, expandir_consulta


class RecuperadorClassico:
    def __init__(self, versiculos: list[dict]):
        self.versiculos = versiculos
        self.vetorizador = TfidfVectorizer(
            preprocessor=normalizar,
            stop_words=sorted(STOPWORDS),
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=r"(?u)\b[a-z]{2,}\b",
        )
        self.matriz = self.vetorizador.fit_transform(v["texto"] for v in versiculos)

    def vetor_consulta(self, pergunta: str):
        return self.vetorizador.transform([expandir_consulta(pergunta)])

    def buscar(self, pergunta: str, k: int = 5, testamento: str | None = None) -> dict:
        t0 = time.perf_counter()
        q = self.vetor_consulta(pergunta)
        # Os vetores TF-IDF já são normalizados (L2), então produto interno = cosseno
        scores = linear_kernel(q, self.matriz).ravel()
        if testamento in ("AT", "NT"):
            mascara = np.array([v["testamento"] == testamento for v in self.versiculos])
            scores = np.where(mascara, scores, -1.0)
        ordem = np.argsort(-scores)[:k]
        resultados = [
            {**self.versiculos[i], "score": round(float(scores[i]), 4)}
            for i in ordem if scores[i] > 0
        ]
        termos = [t for t in self.vetorizador.get_feature_names_out()[q.nonzero()[1]]]
        return {
            "resultados": resultados,
            "termos_reconhecidos": termos,
            "tempo_ms": round((time.perf_counter() - t0) * 1000, 2),
            "metodo": "TF-IDF (1–2 gramas) + similaridade do cosseno",
        }

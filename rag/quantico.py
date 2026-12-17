"""Recuperação quântica (simulada em vetor de estado, NumPy puro).

Pipeline:
 1. TF-IDF -> SVD (LSA) com 2^n dimensões  -> cada versículo vira um vetor real.
 2. Codificação em amplitude: |ψ> = Σ x_i |i>  (n qubits por estado).
 3. SWAP test entre |consulta> e |versículo>: P(ancila=0) = 1/2 + 1/2·|<q|v>|².
    A fidelidade é estimada a partir de "shots" (amostragem binomial), como num hardware real.
 4. Algoritmo de Grover sobre os 2^m melhores candidatos: o oráculo marca os versículos
    de maior fidelidade e a difusão amplifica a probabilidade de medi-los.
"""
import math
import time
import numpy as np
from sklearn.decomposition import TruncatedSVD


def codificar_amplitude(x: np.ndarray) -> np.ndarray:
    norma = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.where(norma == 0, 1.0, norma)


def swap_test(fidelidades: np.ndarray, shots: int, rng: np.random.Generator) -> np.ndarray:
    """Simula a medição da ancila do SWAP test e devolve a fidelidade estimada."""
    p0 = 0.5 + 0.5 * fidelidades
    zeros = rng.binomial(shots, np.clip(p0, 0, 1))
    return np.clip(2 * zeros / shots - 1, 0, 1)


def grover(n_qubits: int, marcados: list[int]) -> dict:
    """Simulação de vetor de estado do algoritmo de Grover."""
    N = 2 ** n_qubits
    M = max(1, len(marcados))
    estado = np.full(N, 1 / math.sqrt(N))
    iteracoes = max(1, math.floor(math.pi / 4 * math.sqrt(N / M)))
    historico = [np.round(estado ** 2, 4).tolist()]
    for _ in range(iteracoes):
        estado[marcados] *= -1                     # oráculo: inverte a fase dos marcados
        estado = 2 * estado.mean() - estado        # difusão: inversão em torno da média
        historico.append(np.round(estado ** 2, 4).tolist())
    return {
        "n_qubits": n_qubits,
        "iteracoes": iteracoes,
        "probabilidades_finais": historico[-1],
        "historico": historico,
        "prob_sucesso": round(float(np.sum(np.array(historico[-1])[marcados])), 4),
        "prob_classica": round(M / N, 4),
    }


class RecuperadorQuantico:
    def __init__(self, classico, n_qubits: int = 4, semente: int = 42):
        self.classico = classico
        self.versiculos = classico.versiculos
        dims = 2 ** n_qubits
        max_dims = min(classico.matriz.shape) - 1
        if dims > max_dims:                        # corpus pequeno: reduz qubits
            n_qubits = max(1, int(math.log2(max_dims)))
            dims = 2 ** n_qubits
        self.n_qubits = n_qubits
        self.svd = TruncatedSVD(n_components=dims, random_state=semente)
        self.estados = codificar_amplitude(self.svd.fit_transform(classico.matriz))
        self.variancia = float(self.svd.explained_variance_ratio_.sum())
        self.semente = semente

    def buscar(self, pergunta: str, k: int = 5, shots: int = 1024,
               testamento: str | None = None, qubits_grover: int = 3) -> dict:
        t0 = time.perf_counter()
        rng = np.random.default_rng(self.semente)
        q_tfidf = self.classico.vetor_consulta(pergunta)
        if q_tfidf.nnz == 0:
            return {"resultados": [], "erro": "Nenhum termo da pergunta foi encontrado no corpus."}
        q = codificar_amplitude(self.svd.transform(q_tfidf))[0]

        fid_exata = (self.estados @ q) ** 2
        fid_est = swap_test(fid_exata, shots, rng)
        if testamento in ("AT", "NT"):
            mascara = np.array([v["testamento"] == testamento for v in self.versiculos])
            fid_est = np.where(mascara, fid_est, -1.0)
            fid_exata = np.where(mascara, fid_exata, -1.0)

        ordem = np.argsort(-(fid_est + 1e-6 * fid_exata))  # desempate pela exata
        resultados = [{
            **self.versiculos[i],
            "score": round(float(fid_est[i]), 4),
            "fidelidade_exata": round(float(fid_exata[i]), 4),
        } for i in ordem[:k] if fid_est[i] > 0]

        # Grover sobre os 2^m melhores candidatos: marca o(s) de maior fidelidade
        N = 2 ** qubits_grover
        candidatos = ordem[:N]
        melhor = fid_est[candidatos[0]]
        marcados = [j for j, i in enumerate(candidatos) if fid_est[i] >= melhor - 0.02][: max(1, N // 4)]
        g = grover(qubits_grover, marcados)
        g["candidatos"] = [self.versiculos[i]["referencia"] for i in candidatos]
        g["marcados"] = [g["candidatos"][j] for j in marcados]

        return {
            "resultados": resultados,
            "grover": g,
            "circuito": self.diagrama(),
            "qubits_estado": self.n_qubits,
            "qubits_total_swap": 2 * self.n_qubits + 1,
            "shots": shots,
            "variancia_explicada": round(self.variancia, 4),
            "tempo_ms": round((time.perf_counter() - t0) * 1000, 2),
            "metodo": f"LSA {2 ** self.n_qubits}D → amplitude encoding ({self.n_qubits} qubits) → SWAP test → Grover",
        }

    def diagrama(self) -> str:
        n = self.n_qubits
        linhas = ["anc : |0>─[H]───────●───────[H]─[M]"]
        for i in range(n):
            linhas.append(f"q{i}  : |0>─[Amp(consulta)]─╳─────────────" if i == 0 else
                          f"q{i}  : |0>─[      ...     ]─╳─────────────")
        for i in range(n):
            linhas.append(f"v{i}  : |0>─[Amp(versículo)]╳─────────────" if i == 0 else
                          f"v{i}  : |0>─[      ...     ]─╳─────────────")
        linhas.append("P(anc=0) = 1/2 + 1/2·|<q|v>|²   (Fredkin / SWAP controlado)")
        return "\n".join(linhas)

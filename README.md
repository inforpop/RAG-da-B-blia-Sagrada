# 📖 RAG da Bíblia Sagrada — Computação Clássica x Computação Quântica

📞 Meus Contatos: [www.inforpop.com](https://www.inforpop.com)
📱 WhatsApp: [55 21 99961-8643](https://wa.me/5521999618643)
✉️ Email: inforpop@hotmail.com
🔗 LinkedIn: [Pedro Paulo Ribeiro](https://www.linkedin.com/in/pedro-paulo-ribeiro-pcd-1451498/) (https://www.linkedin.com/in/pedro-paulo-ribeiro-pcd-1451498/)

![Qualidade, Agilidade, Simplicidade — Diploma de Ciência de Dados](static/img/diploma.png)

Projeto prático de **RAG (Retrieval-Augmented Generation)** para consultar a Bíblia Sagrada em Python,
com um **Dashboard Flask** de duas abas:

| Aba | Recuperação | Geração |
|---|---|---|
| 🖥️ **Computação Clássica** | TF-IDF (1–2 gramas) + similaridade do cosseno, com expansão de sinônimos | Claude (se houver `ANTHROPIC_API_KEY`) ou resposta extrativa |
| ⚛️ **Computação Quântica** | LSA (SVD) → *amplitude encoding* em n qubits → **SWAP test** (fidelidade estimada por *shots*) → **Grover** sobre os 8 melhores candidatos | Igual à aba clássica |

A parte quântica é uma simulação de vetor de estado em NumPy (roda no Heroku sem GPU e sem bibliotecas pesadas);
o mesmo circuito pode ser levado para Qiskit/IBM Quantum.

## Estrutura

```
biblia-rag/
├── app.py                  # Flask: rotas /, /api/classico, /api/quantico, /api/estatisticas, /saude
├── rag/
│   ├── corpus.py           # carga, normalização, stopwords e sinônimos
│   ├── classico.py         # TF-IDF + cosseno
│   ├── quantico.py         # amplitude encoding, SWAP test e Grover
│   └── gerador.py          # geração (Claude ou extrativa)
├── data/biblia_amostra.json  # 120 versículos — Almeida (domínio público), grafia atualizada
├── scripts/importar_biblia.py  # importa a Bíblia completa (CSV ou JSON)
├── templates/index.html    # dashboard com cabeçalho de contatos e as duas abas
├── static/                 # CSS, JS (Chart.js) e a imagem do diploma
├── tests/test_rag.py       # testes com pytest
├── Procfile · requirements.txt · .python-version · app.json
```

## Rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                    # http://localhost:5000
pytest -q                        # 6 testes
```

Opcional (respostas escritas pelo Claude, citando os versículos):
```bash
export ANTHROPIC_API_KEY="sua-chave"        # Windows: set ANTHROPIC_API_KEY=sua-chave
```

## Usar a Bíblia completa

A amostra traz 120 versículos conhecidos. Para indexar os ~31 mil versículos, use um arquivo de uma tradução de
**domínio público** (ex.: Almeida 1911) em CSV (`livro,capitulo,versiculo,texto`) ou JSON aninhado (`chapters`):

```bash
python scripts/importar_biblia.py minha_biblia.csv --traducao "Almeida 1911 (domínio público)"
# gera data/biblia_completa.json
```
e defina `BIBLIA_JSON=data/biblia_completa.json` (localmente ou no Heroku).

## Implantação no Heroku

```bash
git init && git add . && git commit -m "RAG da Bíblia Sagrada - clássico x quântico"
heroku login
heroku create rag-biblia-sagrada
heroku config:set ANTHROPIC_API_KEY=sua-chave     # opcional
heroku config:set BIBLIA_JSON=data/biblia_completa.json   # opcional, se importou a Bíblia completa
git push heroku main
heroku open
```

## Como funciona o RAG

1. **Indexação** — cada versículo é normalizado (minúsculas, sem acentos, sem stopwords) e vetorizado.
2. **Recuperação** — a pergunta é expandida com sinônimos (ex.: *medo → temor*) e comparada a todos os versículos.
3. **Aumento** — os *k* versículos mais relevantes viram o contexto.
4. **Geração** — o Claude responde apenas com base nesse contexto, citando Livro capítulo:versículo;
   sem chave, o sistema devolve uma resposta extrativa com as referências.

### Aba quântica, passo a passo
- **Amplitude encoding:** vetor LSA de 16 dimensões → estado de 4 qubits |ψ⟩ = Σ xᵢ|i⟩.
- **SWAP test:** ancila + 2 registradores (9 qubits); P(ancila = 0) = ½ + ½·|⟨q|v⟩|². A fidelidade é estimada com os *shots* escolhidos no painel.
- **Grover:** com 3 qubits de índice (8 candidatos), ~2 iterações elevam a probabilidade de medir o melhor versículo de 12,5% para ~95%.

---
© Pedro Paulo Ribeiro · [www.inforpop.com](https://www.inforpop.com)

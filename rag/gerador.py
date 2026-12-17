"""Etapa de geração do RAG.

- Com a variável ANTHROPIC_API_KEY: o Claude responde usando SOMENTE os versículos recuperados.
- Sem chave: resposta extrativa (funciona offline e de graça).
"""
import os

PROMPT_SISTEMA = (
    "Você é um assistente de estudo bíblico. Responda em português do Brasil usando SOMENTE os "
    "versículos fornecidos no contexto. Cite a referência (Livro capítulo:versículo) de cada trecho "
    "que usar. Se o contexto não responder à pergunta, diga isso claramente. Seja respeitoso, "
    "objetivo e não invente versículos."
)


def _contexto(versiculos: list[dict]) -> str:
    return "\n".join(f"[{v['referencia']}] {v['texto']}" for v in versiculos)


def resposta_extrativa(pergunta: str, versiculos: list[dict]) -> str:
    if not versiculos:
        return ("Não encontrei versículos relacionados a essa pergunta no corpus carregado. "
                "Tente outras palavras (ex.: amor, fé, paz, perdão, medo, oração).")
    principal = versiculos[0]
    partes = [f"O trecho mais relacionado à sua pergunta é {principal['referencia']}: "
              f"“{principal['texto']}”"]
    if len(versiculos) > 1:
        refs = ", ".join(v["referencia"] for v in versiculos[1:])
        partes.append(f"Também tratam do tema: {refs}.")
    return " ".join(partes)


def gerar_resposta(pergunta: str, versiculos: list[dict]) -> dict:
    chave = os.environ.get("ANTHROPIC_API_KEY")
    if not chave or not versiculos:
        return {"texto": resposta_extrativa(pergunta, versiculos), "gerador": "Extrativo (sem LLM)"}
    try:
        import anthropic
        modelo = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")
        cliente = anthropic.Anthropic(api_key=chave)
        msg = cliente.messages.create(
            model=modelo,
            max_tokens=600,
            system=PROMPT_SISTEMA,
            messages=[{"role": "user", "content":
                       f"Contexto:\n{_contexto(versiculos)}\n\nPergunta: {pergunta}"}],
        )
        texto = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        return {"texto": texto, "gerador": f"Claude ({modelo})"}
    except Exception as e:  # sem internet, chave inválida etc. -> não derruba o app
        return {"texto": resposta_extrativa(pergunta, versiculos),
                "gerador": f"Extrativo (LLM indisponível: {type(e).__name__})"}

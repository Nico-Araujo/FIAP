"""
Genoma360 - GeneGuide (Etapa 4: Orquestração do Assistente)

Fluxo completo:
    pergunta do usuário
        -> busca semântica (backend/rag/buscar.py)
        -> se não encontrado: resposta padrão de "informação não disponível"
           (sem chamar o LLM — 1a camada anti-alucinação)
        -> se encontrado: monta contexto + System Prompt
        -> chama o LLM (pluggable: GeminiLLM real ou MockLLM para testes)
        -> retorna resposta + fontes (ids/páginas dos chunks usados)
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rag"))

from buscar import buscar  
from llm_client import MockLLM, LLMClient  

SYSTEM_PROMPT_PATH = os.path.join(
    os.path.dirname(__file__), "..", "prompts", "system_prompt.txt"
)


def _carregar_system_prompt() -> str:
    with open(SYSTEM_PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()


def _montar_contexto(chunks: list) -> str:
    """Concatena os textos dos chunks recuperados em um único bloco de contexto."""
    blocos = []
    for c in chunks:
        blocos.append(f"[{c['id']}] {c['texto']}")
    return "\n\n".join(blocos)


def perguntar(pergunta: str, llm: LLMClient = None) -> dict:
    """
    Função principal do GeneGuide.

    Retorna:
        {
          "resposta": str,
          "fontes": [ {id, pagina, secao, titulo}, ... ],
          "contexto_usado": bool
        }
    """
    if llm is None:
        llm = MockLLM()

    resultado_busca = buscar(pergunta)

    if not resultado_busca["encontrado"]:
        return {
            "resposta": (
                "Não encontrei essa informação no seu relatório. Se quiser, posso "
                "ajudar com outras partes do relatório que estão disponíveis, como "
                "seus resultados genéticos, ancestralidade ou características."
            ),
            "fontes": [],
            "contexto_usado": False,
        }

    chunks = resultado_busca["chunks"]
    contexto = _montar_contexto(chunks)
    system_prompt = _carregar_system_prompt()

    resposta = llm.gerar_resposta(system_prompt, pergunta, contexto)

    fontes = [
        {
            "id": c["id"],
            "pagina": c["metadata"].get("pagina"),
            "secao": c["metadata"].get("secao"),
            "titulo": c["metadata"].get("titulo"),
        }
        for c in chunks
    ]

    return {
        "resposta": resposta,
        "fontes": fontes,
        "contexto_usado": True,
    }


if __name__ == "__main__":
    perguntas_demo = [
        "O que significa o resultado sobre cafeína?",
        "Explique isso de uma forma que uma pessoa sem conhecimento médico consiga entender: o resultado de lactose.",
        "O que meu relatório diz sobre minha ancestralidade?",
        "Por que o resultado de vitamina D aparece no meu relatório?",
        "Eu tenho risco de desenvolver diabetes?",
        "O que meu relatório diz sobre meu tipo sanguíneo?",
    ]

    for p in perguntas_demo:
        print("=" * 70)
        print(f"PERGUNTA: {p}")
        r = perguntar(p)
        print(f"\nRESPOSTA: {r['resposta']}")
        print(f"\nFONTES: {r['fontes']}")
        print()

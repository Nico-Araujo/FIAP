"""
Genoma360 - Resumo Automático (Fase 5)

Diferente do GeneGuide (que responde perguntas pontuais via RAG sobre
trechos específicos), o resumo automático usa o RELATÓRIO COMPLETO como
entrada — já que o objetivo aqui é dar uma visão geral, não responder a
uma pergunta específica.

Por isso não passamos pela busca semântica: formatamos todo o JSON
estruturado em texto e enviamos como contexto para o LLM, junto com um
prompt específico (prompts/summary_prompt.txt) com suas próprias regras
de simplicidade e não-alarmismo.

O resumo utiliza a mesma interface LLMClient do GeneGuide, portanto pode
usar tanto GeminiLLM quanto MockLLM.
"""

import os
import json
import sys


# ---------------------------------------------------------------------------
# Diretórios
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, BASE_DIR)

from llm_client import MockLLM, LLMClient 

JSON_PATH = os.path.join(
    BASE_DIR,
    "..",
    "..",
    "data",
    "processed",
    "relatorio_estruturado.json",
)

SUMMARY_PROMPT_PATH = os.path.join(
    BASE_DIR,
    "..",
    "..",
    "backend",
    "prompts",
    "summary_prompt.txt",
)


# ---------------------------------------------------------------------------
# Carregamento do prompt
# ---------------------------------------------------------------------------

def _carregar_summary_prompt() -> str:
    """Carrega o prompt específico utilizado para gerar o resumo."""

    with open(SUMMARY_PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()


# ---------------------------------------------------------------------------
# Formatação do relatório
# ---------------------------------------------------------------------------

def _formatar_dados_completos(dados: dict) -> str:
    """
    Converte o JSON estruturado completo em texto para enviar ao LLM.

    O objetivo é preservar todas as informações relevantes do relatório:
    ancestralidade, resultados genéticos e características.
    """

    linhas = []

    # -----------------------------------------------------------------------
    # Ancestralidade
    # -----------------------------------------------------------------------

    if dados.get("ancestralidade"):
        partes = [
            f"{a['regiao']}: {a['percentual']}%"
            for a in dados["ancestralidade"]
        ]

        linhas.append(
            "Ancestralidade: " + "; ".join(partes)
        )

    # -----------------------------------------------------------------------
    # Resultados genéticos
    # -----------------------------------------------------------------------

    for r in dados.get("resultados", []):
        linhas.append(
            f"Resultado: {r['titulo']} "
            f"(categoria: {r['categoria']}, "
            f"classificação: {r['classificacao']}). "
            f"{r['texto_original']}"
        )

    # -----------------------------------------------------------------------
    # Características
    # -----------------------------------------------------------------------

    for c in dados.get("caracteristicas", []):
        linhas.append(
            f"Característica: {c['titulo']}. "
            f"{c['descricao']}"
        )

    return "\n".join(linhas)


# ---------------------------------------------------------------------------
# Geração do resumo
# ---------------------------------------------------------------------------

def gerar_resumo(
    dados: dict = None,
    llm: LLMClient = None
) -> str:
    """
    Gera o resumo automático do relatório completo.

    Parâmetros:
        dados:
            JSON estruturado do relatório.
            Se não informado, será carregado do arquivo padrão.

        llm:
            Implementação de LLMClient.
            Se não informado, utiliza MockLLM para testes locais.

    Retorna:
        String contendo o resumo gerado pelo LLM.
    """

    # -----------------------------------------------------------------------
    # Define o LLM
    # -----------------------------------------------------------------------

    if llm is None:
        llm = MockLLM()

    # -----------------------------------------------------------------------
    # Carrega os dados do relatório
    # -----------------------------------------------------------------------

    if dados is None:
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            dados = json.load(f)

    # -----------------------------------------------------------------------
    # Prepara contexto e prompt
    # -----------------------------------------------------------------------

    dados_texto = _formatar_dados_completos(dados)

    system_prompt = _carregar_summary_prompt()

    # -----------------------------------------------------------------------
    # Usa a mesma interface do GeneGuide:
    #
    # LLMClient.gerar_resposta(
    #     system_prompt,
    #     pergunta,
    #     contexto
    # )
    #
    # Não criamos gerar_resumo() no LLMClient porque o resumo é apenas
    # outro caso de uso da mesma interface de geração.
    # -----------------------------------------------------------------------

    return llm.gerar_resposta(
        system_prompt=system_prompt,
        pergunta="Gere um resumo completo do relatório genético.",
        contexto=dados_texto,
    )


# ---------------------------------------------------------------------------
# Execução direta
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    resumo = gerar_resumo()

    print("=" * 70)
    print("RESUMO AUTOMÁTICO DO RELATÓRIO")
    print("=" * 70)
    print(resumo)
    print()

    print(f"(Tamanho: {len(resumo.split())} palavras)")

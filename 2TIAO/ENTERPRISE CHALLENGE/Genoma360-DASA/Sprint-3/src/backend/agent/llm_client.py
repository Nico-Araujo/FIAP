"""
Genoma360 - Cliente de LLM (plugável)

Este módulo isola a chamada ao LLM em uma única função (`gerar_resposta`),
para que a lógica do GeneGuide (agent/geneguide.py) não dependa de qual
provedor está sendo usado.

MODO REAL (rodar na máquina de vocês):
    1. pip install google-generativeai
    2. Defina a variável de ambiente GEMINI_API_KEY (obtida gratuitamente em
       https://aistudio.google.com/apikey)
    3. Use a classe `GeminiLLM` abaixo.

MODO MOCK (usado neste ambiente sandbox, sem acesso a API externa de LLM):
    A classe `MockLLM` simula uma resposta de LLM de forma determinística e
    respeitando os guardrails, apenas para permitir testar toda a lógica de
    orquestração do GeneGuide (RAG + prompt + guardrails + fontes) sem
    depender de uma chave de API. NÃO é o LLM final do produto.
"""

import os
import re


class LLMClient:
    """Interface comum que qualquer implementação de LLM deve seguir."""

    def gerar_resposta(self, system_prompt: str, pergunta: str, contexto: str) -> str:
        raise NotImplementedError


class GeminiLLM(LLMClient):
    """
    Implementação real usando a API do Google Gemini.
    Requer: pip install google-generativeai
    Requer: variável de ambiente GEMINI_API_KEY
    """

    def __init__(self, model_name: str = "gemini-1.5-flash"):
        import google.generativeai as genai

        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("Defina a variável de ambiente GEMINI_API_KEY para usar o GeminiLLM.")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    def gerar_resposta(self, system_prompt: str, pergunta: str, contexto: str) -> str:
        prompt_completo = (
            f"{system_prompt}\n\n"
            f"CONTEXTO (trechos do relatório):\n{contexto}\n\n"
            f"PERGUNTA DO USUÁRIO:\n{pergunta}\n\n"
            f"RESPOSTA:"
        )
        resposta = self.model.generate_content(prompt_completo)
        return resposta.text


class MockLLM(LLMClient):
    """
    LLM simulado (determinístico), usado apenas para testar a orquestração
    do GeneGuide neste ambiente sandbox, sem acesso a uma API de LLM real.

    Estratégia: aplica os guardrails de forma simples via regras, e gera uma
    resposta template a partir do contexto recuperado — o suficiente para
    validar que RAG + guardrails + rastreabilidade estão funcionando juntos.
    """

    TERMOS_DIAGNOSTICO = [
        "câncer", "cancer", "diabetes", "doença", "doenca", "tenho ", "eu tenho",
        "vou ter", "risco de", "é grave", "e grave", "sintoma",
    ]

    STOPWORDS_PT = {
        "que", "o", "a", "os", "as", "de", "do", "da", "dos", "das", "em", "um",
        "uma", "para", "com", "por", "isso", "essa", "esse", "este", "esta",
        "sem", "forma", "sobre", "meu", "minha", "seu", "sua", "no", "na",
        "nos", "nas", "e", "ou", "se", "consiga", "possa", "pode",
    }

    def _pergunta_pede_diagnostico(self, pergunta: str) -> bool:
        pergunta_lower = pergunta.lower()
        return any(termo in pergunta_lower for termo in self.TERMOS_DIAGNOSTICO)

    def gerar_resposta(self, system_prompt: str, pergunta: str, contexto: str) -> str:
        if self._pergunta_pede_diagnostico(pergunta):
            return (
                "Não posso fazer diagnósticos ou afirmar que você possui, terá ou está "
                "livre de qualquer doença. Este relatório é simulado e de caráter apenas "
                "informativo — para qualquer avaliação de saúde, procure um profissional "
                "qualificado. Posso te ajudar a entender o que o relatório de fato descreve, "
                "se quiser reformular a pergunta."
            )

        if not contexto.strip():
            return (
                "Não encontrei essa informação no seu relatório. Se quiser, posso ajudar "
                "com outras partes do relatório que estão disponíveis."
            )

        # NOTA: um LLM real leria o contexto completo (todos os chunks) e
        # sintetizaria a resposta considerando tudo. Este MockLLM, por ser
        # apenas um substituto para testes offline, escolhe o chunk do
        # contexto com maior sobreposição de palavras de conteúdo (ignorando
        # stopwords) com a pergunta, para simular esse comportamento de forma
        # simples e determinística.
        trechos = contexto.strip().split("\n\n")
        palavras_pergunta = set(re.findall(r"\w+", pergunta.lower())) - self.STOPWORDS_PT

        def pontuar(trecho):
            palavras_trecho = set(re.findall(r"\w+", trecho.lower())) - self.STOPWORDS_PT
            return len(palavras_pergunta & palavras_trecho)

        melhor_trecho = max(trechos, key=pontuar)
        texto_simplificado = re.sub(r"^\[.*?\]\s*", "", melhor_trecho)

        return (
            f"Com base no seu relatório: {texto_simplificado}\n\n"
            "Lembre-se de que isso é uma estimativa simulada e não substitui "
            "avaliação de um profissional de saúde."
        )

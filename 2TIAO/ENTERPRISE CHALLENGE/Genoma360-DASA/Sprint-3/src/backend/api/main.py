"""
Genoma360 - API (Fase 5/6)

Expõe a lógica já implementada (RAG + GeneGuide + Resumo) via HTTP, para
que o frontend (Fase 6) possa consumir sem precisar rodar Python direto.

Rodar (a partir da raiz do repo):
    uvicorn src.backend.api.main:app --reload --port 8000

Endpoints:
    GET  /health              -> healthcheck simples
    GET  /relatorio           -> JSON estruturado completo (perfil, ancestralidade, resultados, características)
    GET  /resumo              -> resumo automático gerado pelo LLM
    POST /geneguide/perguntar -> pergunta ao GeneGuide (RAG + LLM), retorna resposta + fontes

Escolha do LLM:
    Por padrão usa o MockLLM (não requer chave de API, ótimo para
    desenvolver o frontend sem custo). Para usar o Gemini de verdade,
    defina a variável de ambiente USE_GEMINI=true e GEMINI_API_KEY.
"""

import os
import sys
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "..", "rag"))
sys.path.insert(0, os.path.join(BASE_DIR, "..", "agent"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from geneguide import perguntar as geneguide_perguntar  # noqa: E402
from resumo import gerar_resumo  # noqa: E402
from llm_client import MockLLM, GeminiLLM  # noqa: E402

JSON_PATH = os.path.join(BASE_DIR, "..", "..", "data", "processed", "relatorio_estruturado.json")

app = FastAPI(
    title="Genoma360 API",
    description="API do Genoma360 — expõe o GeneGuide (RAG + LLM) e o resumo automático do relatório genético fictício.",
    version="0.1.0",
)

# CORS liberado para desenvolvimento do frontend (ajustar origins em produção)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _obter_llm():
    """
    Decide qual LLM usar com base na variável de ambiente USE_GEMINI.
    Padrão: MockLLM (sem custo, sem chave de API).
    """
    if os.environ.get("USE_GEMINI", "").lower() == "true":
        return GeminiLLM()
    return MockLLM()


class PerguntaRequest(BaseModel):
    pergunta: str


class FonteResponse(BaseModel):
    id: str
    pagina: int | None = None
    secao: str | None = None
    titulo: str | None = None


class PerguntaResponse(BaseModel):
    resposta: str
    fontes: list[FonteResponse]
    contexto_usado: bool


@app.get("/health")
def health():
    return {"status": "ok", "servico": "genoma360-api"}


@app.get("/relatorio")
def obter_relatorio():
    """Retorna o JSON estruturado completo do relatório (para o dashboard)."""
    if not os.path.exists(JSON_PATH):
        raise HTTPException(status_code=404, detail="Relatório estruturado não encontrado.")
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/resumo")
def obter_resumo():
    """Retorna o resumo automático gerado pelo LLM plugável."""
    try:
        llm = _obter_llm()
        resumo = gerar_resumo(llm=llm)
        return {"resumo": resumo}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao gerar resumo: {e}")


@app.post("/geneguide/perguntar", response_model=PerguntaResponse)
def geneguide_endpoint(req: PerguntaRequest):
    """Envia uma pergunta ao GeneGuide (RAG + guardrails + LLM plugável)."""
    if not req.pergunta or not req.pergunta.strip():
        raise HTTPException(status_code=400, detail="O campo 'pergunta' não pode ser vazio.")

    try:
        llm = _obter_llm()
        resultado = geneguide_perguntar(req.pergunta, llm=llm)
        return resultado
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar pergunta: {e}")

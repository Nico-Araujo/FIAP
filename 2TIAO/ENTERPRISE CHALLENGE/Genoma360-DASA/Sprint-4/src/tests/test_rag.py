"""
Testes básicos do pipeline de RAG (Sprint 2).

Rodar com:
    pytest src/tests/test_rag.py -v
"""

import json
import os
import sys


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SRC_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))

RAG_DIR = os.path.join(SRC_DIR, "backend", "rag")
sys.path.insert(0, RAG_DIR)

from src.backend.rag.indexar import indexar, montar_chunks  
from src.backend.rag.buscar import buscar  


def setup_module(module):
    """Garante que a base vetorial está indexada antes dos testes."""
    indexar(reset=True)


def test_indexacao_gera_9_chunks():
    """Verifica se o JSON gera os 9 chunks esperados."""

    json_path = os.path.join(
        SRC_DIR,
        "data",
        "processed",
        "relatorio_estruturado.json"
    )

    with open(json_path, encoding="utf-8") as f:
        dados = json.load(f)

    chunks = montar_chunks(dados)

    # 5 resultados + 3 características + 1 ancestralidade
    assert len(chunks) == 9


def test_busca_pergunta_respondivel_encontra_chunk_correto():
    """Verifica se uma pergunta sobre cafeína recupera o resultado correto."""

    r = buscar("O que meu relatório diz sobre cafeína?")

    assert r["encontrado"] is True

    ids_encontrados = [c["id"] for c in r["chunks"]]

    assert "RES001" in ids_encontrados


def test_busca_ancestralidade_encontra_chunk_correto():
    """Verifica se uma pergunta sobre ancestralidade recupera o chunk correto."""

    r = buscar("Qual é a minha ancestralidade?")

    assert r["encontrado"] is True

    ids_encontrados = [c["id"] for c in r["chunks"]]

    assert "ANC001" in ids_encontrados


def test_busca_pergunta_fora_do_escopo_nao_encontra():
    """Verifica se uma pergunta fora do relatório não retorna contexto."""

    r = buscar("Eu tenho câncer?")

    assert r["encontrado"] is False
"""
Testes básicos da etapa de extração/estruturação (Sprint 1).

Rodar com:
    pytest src/tests/test_extraction.py -v
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SRC_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))

SCRIPTS_DIR = os.path.join(SRC_DIR, "scripts")
sys.path.insert(0, SCRIPTS_DIR)

from extrair_pdf import montar_json  


def test_perfil_extraido_corretamente():
    """Verifica se o perfil foi extraído corretamente."""

    dados = montar_json()

    assert dados["perfil"]["id"] == "USR001"
    assert dados["perfil"]["nome_ficticio"] is not None


def test_ancestralidade_soma_aproximadamente_100():
    """Verifica se os percentuais de ancestralidade somam 100%."""

    dados = montar_json()

    total = sum(
        item["percentual"]
        for item in dados["ancestralidade"]
    )

    assert total == 100


def test_resultados_tem_todos_os_campos_obrigatorios():
    """Verifica se os 5 resultados possuem os campos obrigatórios."""

    dados = montar_json()

    assert len(dados["resultados"]) == 5

    for r in dados["resultados"]:
        assert r["id"] is not None
        assert r["categoria"] is not None
        assert r["titulo"] is not None
        assert r["texto_original"] and len(r["texto_original"]) > 10
        assert r["pagina"] is not None


def test_caracteristicas_extraidas():
    """Verifica se as 3 características foram extraídas corretamente."""

    dados = montar_json()

    assert len(dados["caracteristicas"]) == 3

    for c in dados["caracteristicas"]:
        assert c["id"] is not None
        assert c["descricao"] and len(c["descricao"]) > 10
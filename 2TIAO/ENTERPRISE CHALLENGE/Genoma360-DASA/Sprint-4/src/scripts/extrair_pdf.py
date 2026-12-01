"""
Genoma360 - Pipeline de Ingestão (Etapa 1: Extração + Estruturação)

Fluxo:
    PDF -> texto (pdfplumber, com número de página) -> parsing por marcadores -> JSON estruturado

Este script é intencionalmente simples: usamos os marcadores textuais
"[RESULTADO]" e "[CARACTERISTICA]" (inseridos na geração do relatório fictício)
para dividir o documento em blocos semânticos, que se tornarão os "chunks"
usados no RAG na próxima etapa.
"""

import json
import re
import pdfplumber
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PROJECT_ROOT = os.path.abspath(
    os.path.join(BASE_DIR, "..", "..")
)

PDF_PATH = os.path.join(
    PROJECT_ROOT,
    "src",
    "data",
    "raw",
    "relatorio_genetico_ficticio.pdf"
)

OUTPUT_JSON_PATH = os.path.join(
    PROJECT_ROOT,
    "src",
    "data",
    "processed",
    "relatorio_estruturado.json"
)


def extrair_texto_por_pagina(pdf_path):
    """Retorna lista de (numero_pagina, texto) para cada página do PDF."""
    paginas = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            texto = page.extract_text() or ""
            paginas.append((i + 1, texto))
    return paginas


def parse_perfil(paginas):
    """Extrai dados da capa (ID, nome fictício, data)."""
    texto_capa = paginas[0][1]

    def buscar(padrao, texto):
        m = re.search(padrao, texto)
        return m.group(1).strip() if m else None

    return {
        "id": buscar(r"ID do Paciente:\s*(.+)", texto_capa),
        "nome_ficticio": buscar(r"Nome \(fictício\):\s*(.+)", texto_capa),
        "data_relatorio": buscar(r"Data de emissão:\s*(.+)", texto_capa),
    }


def parse_ancestralidade(paginas):
    """Extrai a tabela de ancestralidade (texto simples, linha a linha)."""
    resultado = []
    for _, texto in paginas:
        if "ANCESTRALIDADE" not in texto:
            continue
        linhas = texto.splitlines()
        for linha in linhas:
            m = re.match(r"^(Europa|África|América Indígena|Ásia)\s+(\d+)%$", linha.strip())
            if m:
                resultado.append({
                    "regiao": m.group(1),
                    "percentual": int(m.group(2)),
                })
    return resultado


def parse_blocos(paginas, marcador):
    """
    Extrai blocos delimitados por um marcador (ex: '[RESULTADO]').
    Cada bloco é dividido em campos por linha ('ID:', 'Categoria:', etc.)
    e o restante do texto é tratado como conteúdo descritivo (texto_original).
    """
    blocos = []
    for pagina_num, texto in paginas:
        if marcador not in texto:
            continue

        # Divide o texto da página em blocos, cada um iniciado pelo marcador
        partes = texto.split(marcador)[1:]  # ignora o que vem antes do 1o marcador

        for parte in partes:
            linhas = [l.strip() for l in parte.strip().splitlines() if l.strip()]
            bloco = {"pagina": pagina_num, "texto_original": ""}
            corpo_linhas = []

            for linha in linhas:
                if linha.startswith("ID:"):
                    bloco["id"] = linha.replace("ID:", "").strip()
                elif linha.startswith("Categoria:"):
                    bloco["categoria"] = linha.replace("Categoria:", "").strip()
                elif linha.startswith("Título:"):
                    bloco["titulo"] = linha.replace("Título:", "").strip()
                elif linha.startswith("Classificação:"):
                    bloco["classificacao"] = linha.replace("Classificação:", "").strip()
                else:
                    corpo_linhas.append(linha)

            bloco["texto_original"] = " ".join(corpo_linhas).strip()
            blocos.append(bloco)

    return blocos


def montar_json(pdf_path=PDF_PATH):
    paginas = extrair_texto_por_pagina(pdf_path)

    perfil = parse_perfil(paginas)
    ancestralidade = parse_ancestralidade(paginas)
    resultados_raw = parse_blocos(paginas, "[RESULTADO]")
    caracteristicas_raw = parse_blocos(paginas, "[CARACTERISTICA]")

    resultados = [
        {
            "id": r.get("id"),
            "categoria": r.get("categoria"),
            "titulo": r.get("titulo"),
            "classificacao": r.get("classificacao"),
            "texto_original": r.get("texto_original"),
            "explicacao_simplificada": None,
            "pagina": r.get("pagina"),
            "secao": "Resultados Genéticos",
        }
        for r in resultados_raw
    ]

    caracteristicas = [
        {
            "id": c.get("id"),
            "titulo": c.get("titulo"),
            "descricao": c.get("texto_original"),
            "pagina": c.get("pagina"),
            "secao": "Características",
        }
        for c in caracteristicas_raw
    ]

    estrutura = {
        "dados_simulados": True,
        "aviso": "Relatório integralmente fictício para demonstração acadêmica.",
        "fontes": {"ancestralidade_pagina": next((numero for numero, texto in paginas if "ANCESTRALIDADE" in texto), None)},
        "perfil": perfil,
        "ancestralidade": ancestralidade,
        "resultados": resultados,
        "caracteristicas": caracteristicas,
    }
    return estrutura


if __name__ == "__main__":
    dados = montar_json()

    with open(OUTPUT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

    print(f"JSON estruturado salvo em: {OUTPUT_JSON_PATH}\n")
    print(f"Perfil: {dados['perfil']}")
    print(f"Ancestralidade: {len(dados['ancestralidade'])} regiões")
    print(f"Resultados: {len(dados['resultados'])} itens")
    print(f"Características: {len(dados['caracteristicas'])} itens")

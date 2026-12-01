"""
Genoma360 - Pipeline de RAG (Etapa 2: Chunking + Embeddings + Indexação)

Estratégia de chunking:
    Cada "resultado" e cada "característica" do JSON estruturado já é uma unidade
    semântica coesa (um resultado genético completo, com título, categoria e
    descrição). Por isso, optamos por chunking "por unidade lógica" em vez de
    chunking por tamanho fixo de caracteres — evita cortar uma explicação no meio
    e mantém o contexto recuperado sempre completo e coerente.

Embeddings:
    Usamos a função de embedding padrão do ChromaDB (ONNXMiniLM_L6_V2), que roda
    localmente via ONNX Runtime — é o mesmo modelo all-MiniLM-L6-v2, mas sem a
    dependência pesada do PyTorch. Isso mantém o ambiente leve e gratuito.

Base vetorial:
    ChromaDB persistente em disco (data/processed/chroma_db), sem necessidade de
    infraestrutura externa.
"""

import json
import chromadb
from .embeddings import TfidfEmbeddingFunction
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PROJECT_ROOT = os.path.abspath(
    os.path.join(BASE_DIR, "..", "..", "..")
)

JSON_PATH = os.path.join(
    PROJECT_ROOT,
    "src",
    "data",
    "processed",
    "relatorio_estruturado.json"
)

CHROMA_PATH = os.path.join(
    BASE_DIR,
    "chroma_db"
)

COLLECTION_NAME = "genoma360_relatorio"


def montar_chunks(dados):
    """
    Transforma o JSON estruturado em uma lista de chunks prontos para indexação.
    Cada chunk carrega: id único, texto (para embedding) e metadados (para
    rastreabilidade na resposta do GeneGuide).
    """
    chunks = []

    # --- Resultados genéticos ---
    for r in dados.get("resultados", []):
        texto = (
            f"Resultado: {r['titulo']}. "
            f"Categoria: {r['categoria']}. "
            f"Classificação: {r['classificacao']}. "
            f"{r['texto_original']}"
        )
        chunks.append({
            "chunk_id": r["id"],
            "texto": texto,
            "metadata": {
                "tipo": "resultado",
                "titulo": r["titulo"],
                "categoria": r["categoria"],
                "classificacao": r["classificacao"],
                "pagina": r["pagina"],
                "secao": r["secao"],
            },
        })

    # --- Características ---
    for c in dados.get("caracteristicas", []):
        texto = f"Característica: {c['titulo']}. {c['descricao']}"
        chunks.append({
            "chunk_id": c["id"],
            "texto": texto,
            "metadata": {
                "tipo": "caracteristica",
                "titulo": c["titulo"],
                "categoria": None,
                "classificacao": None,
                "pagina": c["pagina"],
                "secao": c["secao"],
            },
        })

    # --- Ancestralidade (um único chunk resumindo a seção) ---
    if dados.get("ancestralidade"):
        partes = [f"{a['regiao']}: {a['percentual']}%" for a in dados["ancestralidade"]]
        texto = "Ancestralidade genética estimada (simulada). " + "; ".join(partes) + "."
        chunks.append({
            "chunk_id": "ANC001",
            "texto": texto,
            "metadata": {
                "tipo": "ancestralidade",
                "titulo": "Ancestralidade",
                "categoria": None,
                "classificacao": None,
                "pagina": 2,
                "secao": "Ancestralidade",
            },
        })

    return chunks


def indexar(dados=None, reset=True):
    """Cria (ou recria) a coleção no ChromaDB e indexa todos os chunks."""
    if dados is None:
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            dados = json.load(f)

    chunks = montar_chunks(dados)
    textos = [c["texto"] for c in chunks]

    # ChromaDB não aceita valores None em metadados; removemos chaves nulas
    for c in chunks:
        c["metadata"] = {k: v for k, v in c["metadata"].items() if v is not None}

    # Ajusta a função de embedding TF-IDF sobre todo o corpus de chunks
    embedding_fn = TfidfEmbeddingFunction()
    embedding_fn.fit(textos)

    client = chromadb.PersistentClient(path=CHROMA_PATH)

    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"},
    )

    collection.add(
        ids=[c["chunk_id"] for c in chunks],
        documents=textos,
        metadatas=[c["metadata"] for c in chunks],
    )

    return collection, chunks


if __name__ == "__main__":
    collection, chunks = indexar()
    print(f"{len(chunks)} chunks indexados na coleção '{COLLECTION_NAME}'.")
    for c in chunks:
        print(f"  - [{c['chunk_id']}] ({c['metadata']['tipo']}) {c['texto'][:70]}...")

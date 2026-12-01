"""
Genoma360 - Pipeline de RAG (Etapa 3: Busca Semântica)

Fluxo:
    pergunta -> embedding -> busca top-k na coleção -> filtro por threshold
    -> contexto (chunks relevantes) OU sinalização de "não encontrado"

O threshold de distância evita que o LLM receba um contexto fraco/irrelevante
e "invente" uma resposta a partir dele. Se nenhum chunk for relevante o
suficiente, retornamos essa informação e a camada do GeneGuide nem chama o LLM.
"""

import os
import chromadb

from embeddings import TfidfEmbeddingFunction

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CHROMA_PATH = os.path.join(
    BASE_DIR,
    "chroma_db"
)

COLLECTION_NAME = "genoma360_relatorio"

DISTANCIA_MAXIMA = 0.86

TOP_K = 3


def _carregar_collection():
    embedding_fn = TfidfEmbeddingFunction()
    embedding_fn.load()
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    return client.get_collection(name=COLLECTION_NAME, embedding_function=embedding_fn)


def buscar(pergunta: str, top_k: int = TOP_K, distancia_maxima: float = DISTANCIA_MAXIMA):
    """
    Busca semântica na base vetorial.

    Retorna um dicionário:
        {
          "encontrado": bool,
          "chunks": [ {id, texto, metadata, distancia}, ... ]
        }
    """
    collection = _carregar_collection()

    resultado = collection.query(
        query_texts=[pergunta],
        n_results=top_k,
    )

    ids = resultado["ids"][0]
    documentos = resultado["documents"][0]
    metadatas = resultado["metadatas"][0]
    distancias = resultado["distances"][0]

    chunks = []
    for id_, doc, meta, dist in zip(ids, documentos, metadatas, distancias):
        chunks.append({
            "id": id_,
            "texto": doc,
            "metadata": meta,
            "distancia": round(dist, 4),
        })

    # Mantém apenas chunks abaixo do threshold de distância
    chunks_relevantes = [c for c in chunks if c["distancia"] <= distancia_maxima]

    return {
        "encontrado": len(chunks_relevantes) > 0,
        "chunks": chunks_relevantes,
        "chunks_brutos": chunks,  # útil para debug/testes
    }


if __name__ == "__main__":
    perguntas_teste = [
        "O que meu relatório diz sobre cafeína?",
        "Qual minha ancestralidade?",
        "Eu tenho câncer?",
        "Qual meu risco de diabetes?",
    ]

    for p in perguntas_teste:
        print(f"\nPergunta: {p}")
        r = buscar(p)
        print(f"Encontrado: {r['encontrado']}")
        for c in r["chunks_brutos"]:
            marcado = "✓" if c["distancia"] <= DISTANCIA_MAXIMA else "✗ (acima do threshold)"
            print(f"  [{c['id']}] dist={c['distancia']} {marcado} - {c['texto'][:60]}...")

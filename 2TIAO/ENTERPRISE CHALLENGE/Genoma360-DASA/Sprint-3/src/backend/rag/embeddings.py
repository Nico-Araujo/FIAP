"""
Genoma360 - Função de Embedding (TF-IDF local)

NOTA IMPORTANTE PARA O GRUPO:
    O ambiente de execução usado aqui (sandbox do assistente) bloqueia o download
    do modelo ONNX padrão do ChromaDB (all-MiniLM-L6-v2), pois só libera acesso a
    alguns domínios (PyPI, npm, GitHub). Por isso, implementamos uma função de
    embedding baseada em TF-IDF (scikit-learn), que roda 100% localmente sem
    nenhum download.

    Na máquina de vocês (com internet normal), podem substituir esta classe por:
        from chromadb.utils import embedding_functions
        ef = embedding_functions.DefaultEmbeddingFunction()
    ou por sentence-transformers ("all-MiniLM-L6-v2") diretamente — a arquitetura
    do RAG (chunking, indexação, busca, threshold) continua exatamente a mesma,
    só a função de embedding muda. Isso é justamente o ponto de ter essa camada
    isolada em um único arquivo.

Trade-off documentado (para o README/docs/ia-e-rag.md):
    TF-IDF captura similaridade lexical (palavras em comum), não semântica
    profunda como um embedding neural. Para o escopo deste MVP acadêmico, com
    um relatório pequeno e perguntas que reutilizam vocabulário do relatório
    (ex: "cafeína", "ancestralidade", "lactose"), o TF-IDF já demonstra o
    funcionamento real do pipeline de RAG (busca por similaridade vetorial,
    top-k, threshold). É uma limitação conhecida e aceitável para o MVP.
"""

import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from chromadb import EmbeddingFunction, Documents, Embeddings
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

VECTORIZER_PATH = os.path.join(
    BASE_DIR,
    "tfidf_vectorizer.pkl"
)


class TfidfEmbeddingFunction(EmbeddingFunction):
    """
    Embedding function compatível com a interface do ChromaDB.
    Deve ser "ajustada" (fit) uma vez sobre todo o corpus de chunks antes de
    ser usada para indexar ou para embutir novas perguntas.
    """

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            strip_accents="unicode",
            ngram_range=(1, 2),  # unigramas + bigramas, ajuda a capturar termos como "sensibilidade cafeína"
        )
        self._fitted = False

    def fit(self, textos):
        self.vectorizer.fit(textos)
        self._fitted = True
        with open(VECTORIZER_PATH, "wb") as f:
            pickle.dump(self.vectorizer, f)

    def load(self):
        with open(VECTORIZER_PATH, "rb") as f:
            self.vectorizer = pickle.load(f)
        self._fitted = True

    def __call__(self, input: Documents) -> Embeddings:
        if not self._fitted:
            raise RuntimeError(
                "TfidfEmbeddingFunction não foi ajustada (fit) ainda. "
                "Chame .fit(textos) na indexação ou .load() para reutilizar."
            )
        matriz = self.vectorizer.transform(input)
        return matriz.toarray().tolist()

import os
from .embeddings import TfidfEmbeddingFunction
from .indexar import active_manifest,client_at,COLLECTION_NAME
from ..config import runtime_dir
DISTANCIA_MAXIMA=0.86
TOP_K=3
def buscar(pergunta,top_k=TOP_K,distancia_maxima=None):
    manifest=active_manifest(); path=runtime_dir()/'indices'/manifest['index_version']
    embedding=TfidfEmbeddingFunction(); embedding.load(path/'vectorizer.pkl')
    collection=client_at(path).get_collection(COLLECTION_NAME,embedding_function=None)
    threshold=float(os.getenv('RAG_MAX_DISTANCE','0.86')) if distancia_maxima is None else distancia_maxima
    result=collection.query(query_embeddings=embedding([pergunta]),n_results=min(top_k,collection.count()))
    chunks=[{'id':i,'texto':t,'metadata':m,'distancia':float(d)} for i,t,m,d in zip(result['ids'][0],result['documents'][0],result['metadatas'][0],result['distances'][0])]
    relevant=[c for c in chunks if c['distancia']<=threshold]
    return {'encontrado':bool(relevant),'chunks':relevant,'chunks_brutos':chunks,'index_version':manifest['index_version']}

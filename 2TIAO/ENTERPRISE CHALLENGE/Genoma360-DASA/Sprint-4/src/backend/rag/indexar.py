import json
import os
import time
import uuid
import chromadb
from filelock import FileLock
from chromadb.config import Settings
from .embeddings import TfidfEmbeddingFunction
from ..config import JSON_PATH, runtime_dir, versions
from ..data_validation import validar
from ..observability import event
COLLECTION_NAME='genoma360_relatorio'
def montar_chunks(dados):
    chunks=[]
    for r in dados['resultados']:
        chunks.append({'chunk_id':r['id'],'texto':f"{r['titulo']}. Classificação: {r['classificacao']}. {r['texto_original']}",'metadata':{k:r[k] for k in ['titulo','pagina','secao','categoria','classificacao']}})
    for c in dados['caracteristicas']:
        chunks.append({'chunk_id':c['id'],'texto':f"{c['titulo']}. {c['descricao']}",'metadata':{k:c[k] for k in ['titulo','pagina','secao']}})
    meta={'titulo':'Ancestralidade','secao':'Ancestralidade'}
    if dados.get('fontes',{}).get('ancestralidade_pagina'): meta['pagina']=dados['fontes']['ancestralidade_pagina']
    chunks.append({'chunk_id':'ANC001','texto':'Ancestralidade estimada (simulada). '+'; '.join(f"{a['regiao']}: {a['percentual']}%" for a in dados['ancestralidade']),'metadata':meta})
    return chunks
def client_at(path):
    return chromadb.PersistentClient(path=str(path),settings=Settings(anonymized_telemetry=False))
def active_manifest():
    manifest=json.loads((runtime_dir()/'active.json').read_text())
    if manifest['corpus_version']!=versions()['corpus_version'] or manifest['embedding_version']!=versions()['embedding_version']: raise RuntimeError('Índice incompatível')
    return manifest
def indexar(dados=None,reset=True):
    start=time.perf_counter(); run_id=str(uuid.uuid4()); folder=runtime_dir()
    folder.mkdir(parents=True,exist_ok=True)
    event('pipeline_started',run_id=run_id,stage='validation')
    try:
        data=validar(dados if dados is not None else json.loads(JSON_PATH.read_text(encoding='utf-8')))
        if dados is not None and data!=json.loads(JSON_PATH.read_text(encoding='utf-8')): raise ValueError('Corpus diferente do fixture autorizado')
        chunks=montar_chunks(data)
        event('data_validated',run_id=run_id,chunk_count=len(chunks),status='ok')
        with FileLock(str(folder/'index.lock'),timeout=30):
            if not reset and (folder/'active.json').exists():
                manifest=active_manifest()
                existing=client_at(folder/'indices'/manifest['index_version']).get_collection(COLLECTION_NAME,embedding_function=None)
                if existing.count()!=len(chunks): raise RuntimeError('Contagem do índice inválida')
                event('pipeline_completed',run_id=run_id,status='reused',chunk_count=len(chunks),duration_ms=round((time.perf_counter()-start)*1000,2))
                return existing,chunks
            version=uuid.uuid4().hex; index_dir=folder/'indices'/version; index_dir.mkdir(parents=True)
            texts=[c['texto'] for c in chunks]
            embedding=TfidfEmbeddingFunction(); embedding.fit(texts); embedding.save(index_dir/'vectorizer.pkl')
            collection=client_at(index_dir).create_collection(COLLECTION_NAME,embedding_function=None,metadata={'hnsw:space':'cosine'})
            collection.add(ids=[c['chunk_id'] for c in chunks],documents=texts,metadatas=[c['metadata'] for c in chunks],embeddings=embedding(texts))
            event('index_built',run_id=run_id,index_version=version,chunk_count=collection.count())
            got=collection.get(ids=[c['chunk_id'] for c in chunks])
            if collection.count()!=len(chunks) or set(got['ids'])!={c['chunk_id'] for c in chunks}: raise RuntimeError('Índice inválido')
            manifest={**versions(),'index_version':version,'chunk_count':len(chunks),'metric':'cosine','top_k':3,'distance_cutoff':float(os.getenv('RAG_MAX_DISTANCE','0.86'))}
            event('index_verified',run_id=run_id,index_version=version,status='ok')
            temporary=folder/'active.tmp'; temporary.write_text(json.dumps(manifest,indent=2),encoding='utf-8'); temporary.replace(folder/'active.json')
        event('pipeline_completed',run_id=run_id,status='ok',duration_ms=round((time.perf_counter()-start)*1000,2),**{k:manifest[k] for k in ['index_version','corpus_version','embedding_version','chunk_count']})
        return collection,chunks
    except Exception as exc:
        event('pipeline_failed',run_id=run_id,status='failed',error_category=type(exc).__name__,duration_ms=round((time.perf_counter()-start)*1000,2))
        raise
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--force',action='store_true'); args=parser.parse_args()
    collection,chunks=indexar(reset=args.force)
    print(json.dumps({'status':'ok','chunk_count':len(chunks),'manifest':active_manifest()},ensure_ascii=False))

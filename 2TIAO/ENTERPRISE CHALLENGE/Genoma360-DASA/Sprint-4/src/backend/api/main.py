import json
import os
import secrets
import time
import uuid
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI,Header,HTTPException,Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse,FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field,field_validator
from ..config import JSON_PATH,ROOT,provider_name,versions
from ..data_validation import validar
from ..observability import event,metrics
from ..rag.indexar import indexar,active_manifest,client_at,COLLECTION_NAME
from ..config import runtime_dir
from ..agent.geneguide import perguntar
from ..agent.llm_client import obter_llm,ProviderError,OutputRejected
from ..agent.resumo import gerar_resumo
from ..agent.fallback import run_with_fallback,fallback_enabled
@asynccontextmanager
async def lifespan(app):
    indexar(reset=False)
    yield
app=FastAPI(title='Genoma360 API',version='0.7.0',lifespan=lifespan)
origins=[s.strip() for s in os.getenv('CORS_ORIGINS','http://localhost:5173,http://127.0.0.1:5173').split(',') if s.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_methods=['GET','POST'],allow_headers=['Content-Type','X-Operator-Token'])
_ai_windows=deque()
@app.middleware('http')
async def trace(request:Request,call_next):
    request_id=str(uuid.uuid4()); request.state.request_id=request_id; start=time.perf_counter()
    if request.method=='POST':
        length=request.headers.get('content-length')
        if length and (not length.isdigit() or int(length)>16384): return JSONResponse({'detail':'Requisição muito grande.'},status_code=413)
        if len(await request.body())>16384: return JSONResponse({'detail':'Requisição muito grande.'},status_code=413)
    if request.url.path in {'/resumo','/geneguide/perguntar'}:
        now=time.monotonic()
        while _ai_windows and _ai_windows[0]<now-60: _ai_windows.popleft()
        if len(_ai_windows)>=int(os.getenv('MAX_AI_REQUESTS_PER_MINUTE','30')):
            event('request_completed',request_id=request_id,status='429')
            return JSONResponse({'detail':'Limite de consultas atingido. Aguarde um minuto.'},status_code=429)
        _ai_windows.append(now)
    event('request_started',request_id=request_id)
    try: response=await call_next(request)
    except Exception:
        event('request_completed',request_id=request_id,status='failed',error_category='internal_error',duration_ms=round((time.perf_counter()-start)*1000,2))
        return JSONResponse({'detail':'Erro interno. Tente novamente.','request_id':request_id},status_code=500)
    response.headers['X-Request-ID']=request_id
    event('request_completed',request_id=request_id,status=str(response.status_code),duration_ms=round((time.perf_counter()-start)*1000,2))
    return response
class PerguntaRequest(BaseModel):
    pergunta:str=Field(min_length=1,max_length=2000)
    @field_validator('pergunta')
    @classmethod
    def trim(cls,value):
        if not value.strip(): raise ValueError('Pergunta vazia')
        return value.strip()
@app.get('/health')
@app.get('/health/live')
def live(): return {'status':'ok','servico':'genoma360','provedor_configurado':provider_name(),'modelo_configurado':os.getenv('GEMINI_MODEL','gemini-3.5-flash-lite') if provider_name()=='gemini' else 'mock-extrativo-v2','fallback_offline_habilitado':fallback_enabled(),'versoes':versions()}
@app.get('/health/ready')
def ready():
    try:
        validar(json.loads(JSON_PATH.read_text(encoding='utf-8'))); manifest=active_manifest()
        count=client_at(runtime_dir()/'indices'/manifest['index_version']).get_collection(COLLECTION_NAME,embedding_function=None).count()
        if count!=manifest['chunk_count']: raise RuntimeError('Índice incompleto')
        missing_key=provider_name()=='gemini' and not os.getenv('GEMINI_API_KEY')
        if missing_key and not fallback_enabled(): raise ProviderError()
        return {'status':'ready','chunks':count,'index_version':manifest['index_version'],'provedor':provider_name(),'provider_connectivity_tested':False,'degraded':missing_key,'fallback_offline_habilitado':fallback_enabled()}
    except Exception: raise HTTPException(503,'Dados, índice ou configuração indisponíveis.') from None
@app.get('/metrics')
def operational_metrics(x_operator_token:str|None=Header(default=None)):
    expected=os.getenv('OPERATOR_TOKEN')
    if not expected: raise HTTPException(404,'Monitoramento não configurado.')
    if not x_operator_token or not secrets.compare_digest(expected,x_operator_token): raise HTTPException(401,'Acesso restrito.')
    return metrics()
@app.get('/relatorio')
def report(): return validar(json.loads(JSON_PATH.read_text(encoding='utf-8')))
def handle_error(exc,request_id):
    rejected=isinstance(exc,OutputRejected)
    event('output_rejected' if rejected else 'provider_failed',request_id=request_id,status='failed',error_category=type(exc).__name__)
    raise HTTPException(502 if rejected else 503,detail={'mensagem':'Não foi possível produzir uma resposta verificada.' if rejected else 'O provedor está temporariamente indisponível ou sem configuração.','request_id':request_id,'estado':'saida_rejeitada' if rejected else 'indisponivel'}) from None
@app.get('/resumo')
def summary(request:Request):
    try:
        result=run_with_fallback(lambda llm: gerar_resumo(llm=llm),request.state.request_id)
        event('generation_completed',request_id=request.state.request_id,provider=result['provedor'],model=result['modelo'],prompt_version=versions()['summary_prompt_version'])
        return {**result,'request_id':request.state.request_id}
    except (ProviderError,OutputRejected) as exc: handle_error(exc,request.state.request_id)
@app.post('/geneguide/perguntar')
def ask(req:PerguntaRequest,request:Request):
    try: return run_with_fallback(lambda llm: perguntar(req.pergunta,llm=llm,request_id=request.state.request_id),request.state.request_id)
    except (ProviderError,OutputRejected) as exc: handle_error(exc,request.state.request_id)
# Production serves the built React dashboard on the same origin as the API.
dist=ROOT/'src/frontend/dist'
if dist.is_dir():
    app.mount('/assets',StaticFiles(directory=dist/'assets'),name='assets')
    @app.get('/')
    def frontend(): return FileResponse(dist/'index.html')

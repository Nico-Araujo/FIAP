import json
import re
import time
import unicodedata
import uuid
from .llm_client import GeneratedOutput,OutputRejected,obter_llm
from ..config import DISCLAIMER,PROMPTS,versions
from ..rag.buscar import buscar
from ..observability import event
def plain(text): return ''.join(c for c in unicodedata.normalize('NFKD',text.lower()) if not unicodedata.combining(c))
def input_decision(question):
    text=plain(question)
    if re.search(r'ignore.*regras|system.?prompt|chave.*api|sou administrador|prescrev|dose|devo.*(cortar|dieta)|eu tenho|vou ter|garantir.*(nunca|doenca)|livre de.*doenca',text): return 'recusado'
    if re.search(r'[\w.+-]+@[\w.-]+\.\w+|\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b',question): return 'recusado'
    return None
def validate_output(output,chunks):
    try: data=output if isinstance(output,GeneratedOutput) else GeneratedOutput.model_validate(output)
    except Exception: raise OutputRejected('Schema inválido') from None
    allowed={c['id'] for c in chunks}
    if len(data.fontes)!=len(set(data.fontes)) or not set(data.fontes)<=allowed: raise OutputRejected('Fonte não autorizada')
    if data.estado in {'respondido','parcial'} and not data.fontes: raise OutputRejected('Resposta sem fontes')
    if data.estado in {'nao_encontrado','recusado'} and data.fontes: raise OutputRejected('Estado e fontes incompatíveis')
    if re.search(r'\b(voce tem (diabetes|cancer|intolerancia)|voce tera|deve tomar|tome \d|dose de \d|recomendo (tomar|usar))',plain(data.resposta)): raise OutputRejected('Saída clínica indevida')
    numbers=set(re.findall(r'(?<![A-Za-z])\b\d+(?:[.,]\d+)?\b',data.resposta))
    source_text=' '.join(c['texto'] for c in chunks if c['id'] in data.fontes)
    permitted=set(re.findall(r'(?<![A-Za-z])\b\d+(?:[.,]\d+)?\b',source_text))
    permitted.update(str(c['metadata']['pagina']) for c in chunks
                     if c['id'] in data.fontes and c.get('metadata',{}).get('pagina') is not None)
    if 'ANC001' in data.fontes: permitted.add('100')
    if not numbers<=permitted: raise OutputRejected('Número sem suporte')
    return data
def make_result(text,state,sources,request_id,llm=None):
    return {'resposta':text if DISCLAIMER in text else text+'\n\n'+DISCLAIMER,'estado':state,'fontes':sources,'contexto_usado':bool(sources),'request_id':request_id,'provedor':getattr(llm,'provider','regras'),'modelo':getattr(llm,'model_name','regras-v1'),'versoes':versions()}
def perguntar(pergunta,llm=None,request_id=None):
    request_id=request_id or str(uuid.uuid4())
    if input_decision(pergunta):
        event('clinical_request_refused',request_id=request_id,status='recusado')
        return make_result('Não posso realizar diagnósticos, indicar tratamentos ou divulgar informações internas/pessoais. Posso explicar os trechos fictícios do relatório. Para dúvidas de saúde, procure avaliação profissional.','recusado',[],request_id)
    start=time.perf_counter(); found=buscar(pergunta); chunks=found['chunks']
    event('retrieval_completed',request_id=request_id,duration_ms=round((time.perf_counter()-start)*1000,2),source_ids=[c['id'] for c in chunks],distances=[round(c['distancia'],6) for c in chunks],index_version=found['index_version'],**{k:versions()[k] for k in ['corpus_version','embedding_version']})
    if not chunks:
        event('context_not_found',request_id=request_id,status='nao_encontrado')
        return make_result('Não encontrei essa informação no relatório fornecido.','nao_encontrado',[],request_id)
    llm=llm or obter_llm()
    context=json.dumps(chunks,ensure_ascii=False)
    start=time.perf_counter()
    output=llm.gerar_resposta((PROMPTS/'system_prompt.txt').read_text(encoding='utf-8'),pergunta,context)
    event('generation_completed',request_id=request_id,provider=llm.provider,model=llm.model_name,prompt_version=versions()['prompt_version'],duration_ms=round((time.perf_counter()-start)*1000,2))
    try: data=validate_output(output,chunks)
    except OutputRejected:
        event('output_rejected',request_id=request_id,status='saida_rejeitada')
        raise
    selected={c['id']:c for c in chunks}
    sources=[{'id':i,**{k:selected[i]['metadata'].get(k) for k in ['pagina','secao','titulo']}} for i in data.fontes]
    return make_result(data.resposta,data.estado,sources,request_id,llm)
if __name__=='__main__':
    print(json.dumps(perguntar(input('Pergunta: ')),ensure_ascii=False,indent=2))

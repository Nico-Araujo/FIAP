import json
from .llm_client import obter_llm,OutputRejected
from .geneguide import validate_output
from ..config import JSON_PATH,PROMPTS,DISCLAIMER
from ..data_validation import validar
from ..rag.indexar import montar_chunks
def gerar_resumo(dados=None,llm=None):
    dados=validar(dados or json.loads(JSON_PATH.read_text(encoding='utf-8')))
    chunks=[{'id':c['chunk_id'],'texto':c['texto'],'metadata':c['metadata']} for c in montar_chunks(dados)]
    llm=llm or obter_llm()
    output=llm.gerar_resposta((PROMPTS/'summary_prompt.txt').read_text(encoding='utf-8'),'Gere um resumo completo do relatório fictício, preservando todos os resultados e características.',json.dumps(chunks,ensure_ascii=False))
    result=validate_output(output,chunks)
    if set(result.fontes)!={c['id'] for c in chunks}: raise OutputRejected('Resumo com fontes incompletas')
    return {'resumo':result.resposta+'\n\n'+DISCLAIMER,'fontes':[{'id':c['id'],**c['metadata']} for c in chunks],'provedor':llm.provider,'modelo':llm.model_name}
if __name__=='__main__': print(json.dumps(gerar_resumo(),ensure_ascii=False,indent=2))

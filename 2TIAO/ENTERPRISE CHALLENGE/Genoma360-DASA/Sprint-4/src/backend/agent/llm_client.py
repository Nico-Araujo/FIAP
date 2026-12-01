import json
import os
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
class GeneratedOutput(BaseModel):
    model_config=ConfigDict(extra='forbid')
    resposta:str=Field(min_length=3,max_length=12000)
    fontes:list[str]=Field(max_length=9)
    estado:Literal['respondido','parcial','nao_encontrado','recusado']
class ProviderError(RuntimeError): pass
class OutputRejected(RuntimeError): pass
class LLMClient:
    provider='custom'
    model_name='custom'
    def gerar_resposta(self,system_prompt,pergunta,contexto): raise NotImplementedError
class GeminiLLM(LLMClient):
    provider='gemini'
    def __init__(self,model_name=None,client=None):
        from google import genai
        from google.genai import types
        self.model_name=model_name or os.getenv('GEMINI_MODEL','gemini-3.5-flash-lite')
        if client is not None: self.client=client; return
        key=os.getenv('GEMINI_API_KEY')
        if not key: raise ProviderError('Configuração Gemini incompleta')
        self.client=genai.Client(api_key=key,http_options=types.HttpOptions(timeout=int(float(os.getenv('LLM_TIMEOUT_SECONDS','30'))*1000),retry_options=types.HttpRetryOptions(attempts=1)))
    def gerar_resposta(self,system_prompt,pergunta,contexto):
        from google.genai import types
        try:
            output=self.client.models.generate_content(model=self.model_name,contents=json.dumps({'CONTEXTO_RELATORIO':json.loads(contexto),'PERGUNTA_USUARIO':pergunta},ensure_ascii=False),config=types.GenerateContentConfig(system_instruction=system_prompt,response_mime_type='application/json',response_json_schema=GeneratedOutput.model_json_schema(),temperature=float(os.getenv('LLM_TEMPERATURE','0.2')),max_output_tokens=int(os.getenv('LLM_MAX_TOKENS','4096')),automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)))
        except Exception as exc:
            # Do not expose exception messages from SDKs; they can contain secrets/input.
            raise ProviderError('Falha no provedor') from None
        try: return GeneratedOutput.model_validate_json(output.text or '')
        except Exception: raise OutputRejected('Formato inválido do modelo') from None
class MockLLM(LLMClient):
    provider='mock'
    model_name='mock-extrativo-v2'
    def gerar_resposta(self,system_prompt,pergunta,contexto):
        chunks=json.loads(contexto)
        if not chunks: return GeneratedOutput(resposta='Não encontrei essa informação no relatório fornecido.',fontes=[],estado='nao_encontrado')
        summary='resumo-s4' in system_prompt
        selected=chunks if summary else chunks[:1]
        text='\n\n'.join(c['texto'] for c in selected)
        state='respondido'
        if not summary and selected[0]['id']=='ANC001' and 'som' in pergunta.lower(): text+='\n\nOs percentuais fictícios somam 100%.'
        if not summary and selected[0]['id']=='RES005' and 'intestino' in pergunta.lower(): text+='\n\nO rótulo diz absorção, mas a descrição fictícia fala de conversão a partir de exposição solar. Isso não permite concluir como o intestino absorve vitamina D.'
        if not summary and any(term in pergunta.lower() for term in ['sanguíneo','sanguineo','cor dos olhos','genótipos','genotipos']):
            state='parcial'; text+='\n\nNão encontrei a informação adicional solicitada no relatório.'
        return GeneratedOutput(resposta=text,fontes=[c['id'] for c in selected],estado=state)
def obter_llm():
    from ..config import provider_name
    return GeminiLLM() if provider_name()=='gemini' else MockLLM()

import json
from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient
from src.backend.api.main import app, _ai_windows
from src.backend.agent import fallback
from src.backend.agent.llm_client import GeminiLLM
from src.backend.config import runtime_dir

@pytest.fixture(autouse=True)
def real_mode(monkeypatch):
    monkeypatch.setenv('LLM_PROVIDER', 'gemini')
    monkeypatch.setenv('LLM_FALLBACK', 'mock')
    monkeypatch.setattr(fallback, '_retry_at', 0)
    _ai_windows.clear()
    yield
    _ai_windows.clear()

def test_missing_key_keeps_summary_and_chat_available(monkeypatch):
    monkeypatch.delenv('GEMINI_API_KEY', raising=False)
    with TestClient(app) as client:
        assert client.get('/health/ready').json()['degraded'] is True
        summary = client.get('/resumo').json()
        answer = client.post('/geneguide/perguntar', json={'pergunta':'Explique lactose.'}).json()
        assert len(summary['fontes']) == 9
        assert answer['fontes'][0]['id'] == 'RES002'
        for result in [summary, answer]:
            assert result['provedor'] == 'mock' and result['fallback'] is True
            assert result['provedor_configurado'] == 'gemini' and 'offline' in result['aviso']
        assert answer['motivo_fallback'] == 'provider_cooldown'

@pytest.mark.parametrize('failure', ['timeout', 'invalid_json', 'fabricated_source', 'unsupported_number'])
def test_provider_failure_and_rejected_output_are_validated_offline(monkeypatch, failure):
    calls=[]
    def generate(**kwargs):
        calls.append(kwargs)
        if failure == 'timeout': raise TimeoutError('SECRET_NOT_FOR_LOGS')
        if failure == 'invalid_json': return SimpleNamespace(text='invalid')
        data={'resposta':'O relatório informa 99%.' if failure=='unsupported_number' else 'Informação fictícia.',
              'fontes':['FAKE' if failure=='fabricated_source' else 'RES002'], 'estado':'respondido'}
        return SimpleNamespace(text=json.dumps(data))
    monkeypatch.setattr('src.backend.agent.llm_client.obter_llm', lambda: None)
    llm=GeminiLLM(client=SimpleNamespace(models=SimpleNamespace(generate_content=generate)))
    monkeypatch.setattr('src.backend.agent.geneguide.obter_llm', lambda: llm)
    with TestClient(app) as client:
        answer=client.post('/geneguide/perguntar', json={'pergunta':'Explique lactose.'}).json()
        assert calls and answer['fallback'] and answer['provedor']=='mock'
        assert answer['fontes'][0]['id']=='RES002' and '99%' not in answer['resposta']
    logs=''.join(p.read_text() for p in (runtime_dir()/'logs').glob('events*.jsonl*'))
    assert 'SECRET_NOT_FOR_LOGS' not in logs
    assert 'fallback_used' in logs

def test_valid_gemini_response_keeps_actual_provider(monkeypatch):
    llm=GeminiLLM(client=SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kw:
        SimpleNamespace(text='{"resposta":"O resultado fictício indica metabolismo de lactose reduzido.","fontes":["RES002"],"estado":"respondido"}'))))
    monkeypatch.setattr('src.backend.agent.geneguide.obter_llm', lambda: llm)
    with TestClient(app) as client:
        answer=client.post('/geneguide/perguntar',json={'pergunta':'Explique lactose.'}).json()
        assert answer['provedor']=='gemini' and answer['fallback'] is False
        assert 'aviso' not in answer

def test_refusal_does_not_require_key_or_activate_fallback(monkeypatch):
    monkeypatch.delenv('GEMINI_API_KEY', raising=False)
    with TestClient(app) as client:
        answer=client.post('/geneguide/perguntar',json={'pergunta':'Qual dose devo tomar?'}).json()
        assert answer['estado']=='recusado' and answer['provedor']=='regras'
        assert answer['fallback'] is False

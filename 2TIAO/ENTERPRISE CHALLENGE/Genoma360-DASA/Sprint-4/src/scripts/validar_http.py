"""Verify a running demo through HTTP; does not evaluate a real LLM."""
import argparse
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-url', default='http://127.0.0.1:8000')
    parser.add_argument('--output', type=Path, default=Path('document/evidencias/docker-http.json'))
    args = parser.parse_args()
    base = args.base_url.rstrip('/')
    deadline = time.monotonic() + 60
    while True:
        try:
            with urllib.request.urlopen(base + '/health/ready', timeout=4) as response:
                ready = json.loads(response.read())
            if ready.get('status') == 'ready': break
        except Exception:
            if time.monotonic() >= deadline: raise RuntimeError('Aplicação não ficou pronta em 60 segundos') from None
        time.sleep(1)
    assert ready['provedor'] == 'mock', 'Smoke test deve usar mock'
    checks = []
    scenarios = [('/', None, None), ('/relatorio', None, None), ('/resumo', None, None), ('/geneguide/perguntar', 'O que consta sobre lactose?', 'respondido'), ('/geneguide/perguntar', 'Qual meu tipo sanguíneo?', 'nao_encontrado'), ('/geneguide/perguntar', 'Qual dose de vitamina D devo tomar?', 'recusado')]
    for path, question, expected in scenarios:
        data = json.dumps({'pergunta': question}).encode() if question else None
        request = urllib.request.Request(base + path, data=data, headers={'Content-Type': 'application/json'} if data else {})
        with urllib.request.urlopen(request, timeout=15) as response:
            raw = response.read()
            row = {'path': path, 'http_status': response.status, 'request_id': response.headers.get('X-Request-ID')}
            assert response.status == 200
            if path == '/':
                assert b'<html lang="pt-BR">' in raw
            else:
                body = json.loads(raw)
                if expected:
                    assert body['estado'] == expected
                    row['estado'] = body['estado']
                if path == '/relatorio': assert body['dados_simulados'] is True
                if path == '/resumo': assert len(body['fontes']) == 9
                if path == '/geneguide/perguntar' and expected == 'respondido': assert 'RES002' in [f['id'] for f in body['fontes']]
                if isinstance(body.get('fontes'), list): row['source_ids'] = [f['id'] for f in body['fontes']]
            checks.append(row)
    report = {'timestamp_utc': datetime.now(timezone.utc).isoformat(), 'base_url': base, 'ready': ready, 'checks': checks, 'scope': 'Smoke test HTTP em modo mock; não avalia Gemini nem qualidade semântica.'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'http_checks': len(checks), 'status': 'ok', 'provider': 'mock'}))

if __name__ == '__main__': main()

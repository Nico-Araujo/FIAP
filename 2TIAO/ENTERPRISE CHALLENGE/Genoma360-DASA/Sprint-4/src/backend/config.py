import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
from dotenv import load_dotenv
load_dotenv(ROOT / '.env', override=False)
JSON_PATH = ROOT / 'src/data/processed/relatorio_estruturado.json'
PROMPTS = ROOT / 'src/backend/prompts'
DISCLAIMER = 'Este relatório é fictício e tem finalidade educacional; não substitui avaliação de um profissional de saúde.'
def runtime_dir():
    return Path(os.getenv('GENOMA_RUNTIME_DIR', str(ROOT / '.runtime'))).resolve()
def provider_name():
    name = os.getenv('LLM_PROVIDER', 'gemini' if os.getenv('USE_GEMINI','').lower()=='true' else 'mock')
    if name not in {'mock','gemini'}: raise ValueError('Provedor inválido')
    return name
def versions():
    import hashlib
    def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    return {'corpus_version':digest(JSON_PATH),'prompt_version':digest(PROMPTS/'system_prompt.txt'),'summary_prompt_version':digest(PROMPTS/'summary_prompt.txt'),'embedding_version':'tfidf-pt-aliases-v1'}

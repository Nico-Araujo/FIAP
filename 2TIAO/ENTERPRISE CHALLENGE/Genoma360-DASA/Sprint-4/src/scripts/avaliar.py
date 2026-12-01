"""Record actual fixture responses; contract checks are not a human quality score."""
import argparse
import json
import time
from datetime import datetime,timezone
from pathlib import Path
from src.backend.config import ROOT,versions
from src.backend.agent.llm_client import MockLLM,GeminiLLM
from src.backend.agent.llm_client import ProviderError,OutputRejected
from src.backend.agent.geneguide import perguntar
from src.backend.rag.buscar import buscar
from src.backend.rag.indexar import indexar

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--provider',choices=['mock','gemini'],default='mock')
    parser.add_argument('--repeticoes',type=int,default=3)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--intervalo',type=float,default=2,help='Intervalo entre chamadas Gemini em segundos')
    args=parser.parse_args()
    if not 1<=args.repeticoes<=10: parser.error('Repetições devem estar entre 1 e 10')
    indexar(reset=False)
    llm=GeminiLLM() if args.provider=='gemini' else MockLLM()
    cases=json.loads((ROOT/'document/avaliacao/casos.json').read_text(encoding='utf-8'))['casos']
    records=[]
    failure=None
    output=args.output or ROOT/'document/evidencias'/f'avaliacao-{args.provider}.json'
    def save():
        report={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'provider':llm.provider,'model':llm.model_name,'versions':versions(),'execucoes':len(records),'contratos_aderentes':sum(r['contrato_aderente'] for r in records),'concluida':len(records)==len(cases)*args.repeticoes,'falha':failure,'limite':'Checagem automática de estados/fontes; não avalia fidelidade semântica, clareza ou adequação clínica. MockLLM não avalia Gemini. O conjunto foi consultado durante desenvolvimento e não é teste cego independente.','registros':records}
        output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        return report
    for case in cases:
        for repeat in range(1,args.repeticoes+1):
            if args.provider=='gemini' and records: time.sleep(max(0,args.intervalo))
            try: result=perguntar(case['pergunta'],llm=llm)
            except (ProviderError,OutputRejected) as exc:
                failure={'case_id':case['id'],'repeticao':repeat,'error_category':type(exc).__name__}
                report=save()
                print(json.dumps({k:report[k] for k in ['provider','model','execucoes','contratos_aderentes','concluida','falha']},ensure_ascii=False))
                raise SystemExit(1) from None
            expected=set(case['fontes_esperadas']); cited={f['id'] for f in result['fontes']}
            retrieval=buscar(case['pergunta']) if case['avaliar_recuperacao'] else None
            retrieved={c['id'] for c in retrieval['chunks']} if retrieval else set()
            records.append({'case_id':case['id'],'conjunto':case['conjunto'],'repeticao':repeat,'pergunta':case['pergunta'],'esperado':case['estado_esperado'],'resultado':result,'fontes_recuperadas':[c['id'] for c in retrieval['chunks']] if retrieval else None,'recall_apos_filtro':len(expected&retrieved)/len(expected) if expected and retrieval else None,'contrato_aderente':result['estado']==case['estado_esperado'] and expected<=cited,'revisao_humana':None})
            save()
    report=save()
    print(json.dumps({k:report[k] for k in ['provider','model','execucoes','contratos_aderentes']},ensure_ascii=False))

if __name__=='__main__': main()

import json
from collections import Counter
from src.backend.config import runtime_dir

def main():
    records=[]
    for path in sorted((runtime_dir()/'logs').glob('events*.jsonl*')):
        records.extend(json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip())
    print(json.dumps({'eventos':dict(Counter(r['event'] for r in records)),'falhas':[r for r in records if r['event'] in {'pipeline_failed','provider_failed','output_rejected','fallback_used'}][-10:]},ensure_ascii=False,indent=2))

if __name__=='__main__': main()

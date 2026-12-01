import json
import threading
from collections import Counter, deque
from datetime import datetime, timedelta, timezone
from .config import runtime_dir
_lock=threading.Lock()
_counts=Counter()
_latencies=deque(maxlen=200)
FIELDS={'request_id','run_id','stage','status','duration_ms','source_ids','distances','corpus_version','index_version','embedding_version','prompt_version','provider','model','error_category','chunk_count'}
def event(name, **fields):
    row={'timestamp':datetime.now(timezone.utc).isoformat(),'event':name}
    row.update({k:v for k,v in fields.items() if k in FIELDS})
    folder=runtime_dir()/'logs'
    with _lock:
        folder.mkdir(parents=True,exist_ok=True)
        cutoff=datetime.now(timezone.utc)-timedelta(days=7)
        for old in folder.glob('*.jsonl*'):
            if datetime.fromtimestamp(old.stat().st_mtime,timezone.utc)<cutoff: old.unlink()
        stem='events-'+datetime.now(timezone.utc).strftime('%Y-%m-%d')+'.jsonl'
        path=folder/stem
        if path.exists() and path.stat().st_size>=10*1024*1024:
            (folder/(stem+'.5')).unlink(missing_ok=True)
            for i in range(4,0,-1):
                old=folder/f'{stem}.{i}'
                if old.exists(): old.replace(folder/f'{stem}.{i+1}')
            path.replace(folder/(stem+'.1'))
        with path.open('a',encoding='utf-8') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n')
        for old in sorted(folder.glob('events*.jsonl*'), key=lambda p:p.stat().st_mtime, reverse=True)[6:]: old.unlink()
        _counts[name]+=1
        if name=='request_completed': _latencies.append(fields.get('duration_ms',0))
    return row
def metrics():
    with _lock: return {'events':dict(_counts),'request_latency_ms_last_200':list(_latencies),'scope':'current_process'}

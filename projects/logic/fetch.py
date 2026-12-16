"""Acquire the public, credited sound and type masters. No account or API keys."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import requests,json,hashlib
REF=D/'refs'
SOUND=D/'assets'
def get(url,path,sha=None):
    if path.exists():data=path.read_bytes()
    else:
        response=requests.get(url,timeout=60)
        response.raise_for_status()
        data=response.content
    if sha and hashlib.sha256(data).hexdigest()!=sha:
        raise ValueError(f'Original changed, check timing before rebuilding {path.name}.')
    if not path.exists():path.write_bytes(data)
    print(path.name,len(data))
    return data
if __name__=='__main__':
    for name,row in json.loads((SOUND/'sources.json').read_text('utf-8-sig')).items():
        get(row['url'],SOUND/name,row.get('sha256'))

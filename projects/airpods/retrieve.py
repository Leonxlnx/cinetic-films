"""Reacquire source material locally after checking applicable rights.
Run only if the existing shared references are missing.
"""
from pathlib import Path
import argparse,hashlib,json,sys,urllib.request
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
def existing(name):
    candidates=(HERE/'source'/name,HERE.parent/'assets'/name,
                HERE.parents[1]/'film'/'sound'/name)
    return next((f for f in candidates if f.is_file()),candidates[0])
def retrieve(name,url,expected='',offline=False):
    dest=existing(name)
    if dest.exists():
        body=dest.read_bytes()
    elif offline or not url:
        raise FileNotFoundError(f'{name} is unavailable locally. Check the input preparation notes in README.md.')
    else:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req,timeout=45) as response:body=response.read()
    digest=hashlib.sha256(body).hexdigest()
    if expected and digest!=expected:raise ValueError(f'{name} has changed at the source. Check its version before continuing.')
    if not dest.exists():dest.write_bytes(body)
    print(name,digest)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--offline',action='store_true',help='Check the local originals without downloading anything.')
    args=parser.parse_args()
    if not args.offline:(HERE/'source').mkdir(exist_ok=True)
    for index in ('artwork.json','sources.json'):
        for name,row in json.loads((HERE/index).read_text('utf8')).items():
            budget(HERE)
            retrieve(name,row.get('url'),row['sha256'],args.offline)

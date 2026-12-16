"""Resource bounds, deterministic paths and small receipts."""
import os,sys,json,hashlib,time
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(1,str(H.parent))
import guard
guard.gentle()
def room():
    return guard.budget(H,10)
room()
RAW,SEE,AUDIO,CACHE,V=(H/x for x in ('raw','study','audio','cache','review'))
def sign(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p):return json.loads(Path(p).read_text('utf8'))
def save(p,doc):
    q=Path(p).with_suffix('.writing')
    q.write_text(json.dumps(doc,ensure_ascii=False,indent=2),'utf8')
    q.replace(p)
def here(p):return os.path.relpath(str(p),H).replace('\\','/')

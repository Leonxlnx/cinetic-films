"""Keep a verified copy of take A. Run in the shared queue."""
from pathlib import Path
import sys,hashlib,json,shutil
P=Path(__file__).resolve().parents[1]
A=P/'earlier'
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
OLD='626daa2956f9eeed580f57fc9963c13d8875517ae16b630354b18b7802b25516'
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(path):return json.loads(path.read_text('utf-8-sig'))
def test(root):
    assert digest(root/'final.mp4')==OLD
    files=read(root/'cache'/'final.job.json')['files']
    for name,value in files.items():
        src=root/name
        if not src.exists():src=root/'cache'/name
        assert digest(src)==value,name
    for name,value in read(root/'experiment'/'frozen.json').items():
        assert digest(root/name)==value,name
    return len(files)
def archive():
    guard.budget(P,10)
    if A.exists():
        verify()
        return
    print('Approved hashes',test(P),flush=True)
    data=sorted(x for x in P.rglob('*') if x.is_file()and '__pycache__'not in x.parts)
    sources={x.relative_to(P).as_posix():x for x in data}
    sources['support/guard.py']=P.parent/'guard.py'
    A.mkdir()
    manifest={}
    for i,(name,src) in enumerate(sources.items()):
        if i%50==0:guard.budget(P,10)
        dest=A/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        assert not dest.exists()
        manifest[name]={'sha256':digest(src),'bytes':src.stat().st_size}
        shutil.copy2(src,dest)
    (A/'inventory.json').write_text(json.dumps(manifest,indent=2)+'\n','utf-8')
    verify()
def verify():
    guard.budget(P,10)
    files=read(A/'inventory.json')
    for name,data in files.items():
        assert (A/name).stat().st_size==data['bytes']
        assert digest(A/name)==data['sha256'],name
    print('Verified archival files',len(files),'bytes',sum(k['bytes']for k in files.values()),
        'program inputs',test(A),'master',OLD,flush=True)
def stage():
    verify()
    path=P/'experiment'/'rebuild'
    if path.exists():raise FileExistsError('Archive staging path already in use')
    show=path/'sylloom'
    shutil.copytree(A,show)
    shutil.copy2(A/'support'/'guard.py',path/'guard.py')
    test(show)
    print('Editable A staged in',show,flush=True)
if __name__=='__main__':{'archive':archive,'verify':verify,'stage':stage}[sys.argv[1]]()

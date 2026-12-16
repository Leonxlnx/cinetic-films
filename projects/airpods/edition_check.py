"""Compare original and local-only film source in independent interpreters."""
from pathlib import Path
import sys,subprocess,hashlib,os,json,zipfile,argparse
HERE=Path(__file__).resolve().parent
PROJECTS=HERE.parent
sys.path.insert(0,str(PROJECTS))
from guard import gentle,budget
gentle()
from masterplan import file_hash,save
from edition import DEST

SAMPLE='''
from pathlib import Path
import sys,json,hashlib
sys.path[:0]=[str(Path("projects").resolve()),str(Path("projects/airpods").resolve())]
from guard import gentle,budget
gentle()
import masterplan as p
from cut import Film
import numpy as np
anchor=json.load(open("projects/airpods/reference.json")) if Path("projects/airpods/reference.json").exists() else None
stamp=p.inputs()[0]
if anchor:assert stamp["assets"]==anchor["assets"]
film=Film(384,4)
frames={}
for k in (0,167,430,615,677,824,1037,1391,1814,2144,2215,2216,2221,2231,2342,2542):
    budget(p.ROOT)
    rgb=np.ascontiguousarray(film.frame(k/60.))
    frames[str(k)]=hashlib.sha256(rgb).hexdigest()
print(json.dumps(dict(width=384,height=216,render=stamp["hash"],frames=frames,assets=stamp["assets"])))
'''

def run(root,script,options):
    env=os.environ.copy()
    if root==DEST:env['AFTER_HOURS_WORKSPACE']=str(PROJECTS.parent)
    else:env.pop('AFTER_HOURS_WORKSPACE',None)
    r=subprocess.run([sys.executable,'-B',*script],cwd=root,env=env,capture_output=True,text=True)
    if r.returncode:
        print(r.stdout,r.stderr)
        raise RuntimeError('Film validation failed')
    if options:return json.loads(r.stdout.splitlines()[-1])
    return r.stdout.splitlines()[-1]

def main():
    archive=HERE/'After-Hours-Editable.zip'
    with zipfile.ZipFile(archive) as zip:
        index=json.loads(zip.read('manifest.json'))
        for name,value in index.items():
            assert file_hash(DEST/name)==hashlib.sha256(zip.read(name)).hexdigest()==value
    check=run(DEST,['projects/airpods/retrieve.py','--offline'],False)
    print(check,flush=True)
    signatures={}
    for root,role in [(PROJECTS.parent,'production'),(DEST,'editable')]:
        budget(HERE)
        sample=run(root,['-c',SAMPLE],True)
        signatures[role]=sample
        print(role,sample['render'],len(sample['frames']),'frames',flush=True)
    a=signatures['production'];b=signatures['editable']
    assert a['assets']==b['assets']
    mismatch=[k for k in a['frames'] if a['frames'][k]!=b['frames'][k]]
    receipt=dict(archive=file_hash(archive),members=len(index)+1,verification=check,production=a['render'],
        editable=b['render'],frames=a['frames'],size=[a['width'],a['height']],mismatched_frames=mismatch)
    save(HERE/'recovery'/'edition.json',receipt)
    print('Mismatched frames',mismatch,flush=True)
    if mismatch:raise ValueError(mismatch)
if __name__=='__main__':main()

"""An encoded, scored proof and a self-contained snapshot of the film design."""
from film import *
from export import encoder
from needle import record
from guard import report
from film_screen import Study
import hashlib,zipfile,argparse

def digest(file):
    with open(file,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def save(tag,metadata):
    directory=ROOT/'research'/tag
    directory.mkdir(exist_ok=True,parents=True)
    file=ROOT/(tag+'.mp4')
    archive=directory/'design.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
        for src in sorted(ROOT.iterdir()):
            if src.suffix in {'.py','.frag','.vert','.glsl','.md'} or src.name.startswith(tag+'-') and src.suffix=='.json':
                z.write(src,src.name)
    metadata['sha256']={f.name:digest(f) for f in [file,archive,ROOT/(tag+'.wav')]}
    (directory/'study.json').write_text(json.dumps(metadata,indent=2),'utf8')
    print(file.name,file.stat().st_size,metadata['sha256'][file.name],flush=True)

def run(tag='draft-a',width=960,scale=1.5,samples=3,edition=0):
    file=ROOT/(tag+'.mp4')
    if file.exists():raise FileExistsError(file)
    meta=dict(width=width,scale=scale,samples=samples,edition=edition,fps=60,frames=END,
              boundaries=PARTS)
    record(tag)
    start=time.monotonic()
    scene=Film(width,scale,edition)
    editorial=Study()
    proc=encoder(scene.lens.screen.size,file,0,END,mix=tag+'.wav',crf=14)
    raw={}
    try:
        for k in range(END):
            budget(ROOT)
            pic=scene.frame(k,samples)
            editorial.add(k,pic)
            if k%120==0 or k==END-1 or any(k in (a,b-1) for _,a,b in PARTS):
                raw[k]=hashlib.sha256(pic).hexdigest()
            proc.stdin.write(pic)
            if k%120==0 or k==END-1:
                dt=time.monotonic()-start
                print(k,'of',END,round(dt,2),'s',round((k+1)/dt,2),'fps',report(ROOT),flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():raise ValueError('Encode failed')
    meta.update(seconds=time.monotonic()-start,reference=raw)
    save(tag,meta)
    editorial.save(tag)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='draft-a')
    p.add_argument('--edition',default=0,type=int)
    args=p.parse_args()
    run(args.name,edition=args.edition)

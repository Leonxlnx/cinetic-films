"""Keep a local record of each chosen test. No raw image or sound files."""
from pathlib import Path
import hashlib,sys,json,zipfile
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name):
    folder=ROOT/'research'/name;folder.mkdir(parents=True,exist_ok=True)
    file=ROOT/(name+'.mp4')
    archive=folder/'design.zip'
    if archive.exists():raise FileExistsError(archive)
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for src in sorted(ROOT.iterdir()):
            if src.suffix in {'.py','.frag','.vert','.glsl','.json','.md'}:
                z.write(src,src.name)
    hashes={p.name:digest(p) for p in (file,archive)}
    hashes['cache']={f.name:digest(f) for f in (ROOT/'cache').glob('*') if f.is_file()}
    (folder/'study.json').write_text(json.dumps(hashes,indent=2),'utf8')
    print(file.name,hashes[file.name])
if __name__=='__main__':save(sys.argv[1])

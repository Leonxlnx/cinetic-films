"""Check the local source package and prepare only this project's work folders."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
import json, hashlib, subprocess
from importlib.metadata import version

def hashfile(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()
def check():
    guard.budget(P,10)
    for name in ('cache','study','proof','art'):
        (P/name).mkdir(exist_ok=True)
    records=json.loads((P/'assets'/'sources.json').read_text('utf-8-sig'))
    assert set(records)=={'Onest','designed','kick','clap','cloth'}
    verified={}
    for title,entry in records.items():
        name=title+('.ttf' if title=='Onest'else '.mp3')
        path=P/'assets'/name
        if not path.is_file():
            raise FileNotFoundError(f"{name} is needed from {entry['record']}")
        digest=hashfile(path)
        if digest!=entry['sha256']:
            raise ValueError(f"{name} differs from the credited source. Check its release before rebuilding.")
        verified[name]=dict(bytes=path.stat().st_size,sha256=digest)
    license=P/'assets'/'OFL.txt'
    assert 'Onest Project Authors'in license.read_text('utf-8-sig')
    verified['OFL.txt']=dict(bytes=license.stat().st_size,sha256=hashfile(license))
    versions={k:version(k) for k in ('skia-python','uharfbuzz','numpy','scipy','opencv-python-headless',
        'Pillow','pyloudnorm','soundfile','psutil')}
    apps={}
    for app in ('ffmpeg','ffprobe'):
        first=subprocess.check_output([app,'-version']).decode('utf-8','replace').splitlines()[0]
        apps[app]=first.split(' Copyright')[0]
    meta=dict(assets=verified,python=sys.version.split()[0],versions=versions,programs=apps)
    (P/'proof'/'materials.json').write_text(json.dumps(meta,indent=2)+'\n','utf-8')
    print('Local inputs verified',list(verified))
    print('Python',meta['python'],versions,apps)
if __name__=='__main__':check()

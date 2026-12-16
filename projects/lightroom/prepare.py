"""Rebuild the photographed relief, print plates, editor textures and score offline."""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
ASSETS=ROOT/'source'
TEX=ROOT/'cache'
HERE=ROOT/'research'
PHASES=('relief','typography','sky','water','sound')
CHAIN={
    'relief':['plate.py'],
    'typography':['press.py','fraction.py','question.py'],
    'sky':['register.py','control.py','masks.py'],
    'water':['wetpress.py','duskui.py','detail.py','trails.py'],
}
def check():
    files=json.loads((ROOT/'source-inputs.json').read_text('utf8'))['inputs']
    problems=[]
    for row in files:
        p=ROOT.parent/row['path']
        if not p.exists() and row['path'].startswith('assets/kenney-interface/'):p=ASSETS/p.name
        if not p.exists():
            problems.append(f"Missing {row['path']}")
            continue
        with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        if digest!=row['sha256']:problems.append(f"Changed {row['path']}")
    if problems:raise SystemExit('\n'.join(problems))
    print(len(files),'inputs match the source receipts.',flush=True)
def write_sound():
    from underwater import record
    record('monitor')
    mix=(ROOT/'monitor-cues.json').read_bytes()
    if json.loads(mix.decode('utf8'))!=json.loads((ROOT/'cues.json').read_text('utf8')):
        raise RuntimeError('The regenerated cues differ from the original cue sheet. Review monitor-cues.json and update cues.json for your edit.')
def main(options):
    HERE.mkdir(exist_ok=True)
    TEX.mkdir(exist_ok=True)
    if not options.changed:check()
    if options.check:return
    if options.solve:
        budget(ROOT)
        subprocess.run([sys.executable,str(ROOT/'terrain.py')],check=True)
    for name in PHASES:
        if name not in options.stages:continue
        if name=='sound':
            budget(ROOT)
            write_sound()
            continue
        for program in CHAIN[name]:
            budget(ROOT)
            print(name,program,flush=True)
            subprocess.run([sys.executable,str(ROOT/program)],check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true',help='Only verify the source files.')
    p.add_argument('--changed',action='store_true',help='Allow intentionally different source files.')
    p.add_argument('--solve',action='store_true',help='Recompute the included telephoto camera fit.')
    p.add_argument('--stages',nargs='+',choices=PHASES,default=list(PHASES))
    main(p.parse_args())

"""Run constrained, restartable checks in isolated interpreter processes."""
from pathlib import Path
import json
import subprocess as sp
import sys
import time
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE));sys.path.insert(0,str(BASE.parent))
import master
master.guard.gentle()
START=time.monotonic()
EDITION='theorem-master'
S=BASE/'scratch'
D=S/EDITION
Q=S/(EDITION+'-proof')
Q.mkdir(exist_ok=True)
def run(*a,products):
    if all(p.is_file() for p in products):
        print('Existing',*products,flush=True)
        return
    now=time.monotonic()
    master.guard.budget(BASE)
    print('Start',*a,'at',round(now-START,2),flush=True)
    sp.run([sys.executable,*map(str,a)],check=True,cwd=BASE)
    if not all(p.is_file() for p in products):raise IOError(products)
    print('Done',a[0],round(time.monotonic()-now,2),master.guard.report(BASE),flush=True)
def ready():
    rec=master.load(D/'receipt.json')
    if rec['master_sha256']!=master.hash_file(D.with_suffix('.mp4')):raise ValueError('Edited movie.')
    master.verify_plan(D,master.load(D/'plan.json'))
    if master.project_record(BASE)!=master.load(D/'plan.json')['hashes']:raise ValueError('Current source changed.')
    ref=master.load(S/'theorem-f/receipt.json')
    if ref['picture_source']!=rec['picture_source'] or ref['audio']!=rec['audio']:raise ValueError('Proof differs from final artwork or sound.')
    print('Master',rec['master_sha256'],flush=True)
if __name__=='__main__':
    ready()
    picture=Q/'picture'
    out_audio=Q/'audio'
    if not (picture/'decoded.json').exists():
        run('verify.py',EDITION,'--audio',products=[picture/'decoded.json',out_audio/'audio-measurements.json'])
    run('match_audio.py',EDITION,products=[out_audio/'matches.json',out_audio/'audio-measurements.json'])
    run('contacts.py',EDITION,products=[out_audio/'contacts.json'])
    run('verify.py',EDITION,'--control',products=[Q/'controls/absolute.json'])
    run(S/'reading.py',EDITION,products=[S/'projection'/(EDITION+'-4.png')])
    run('mix_parts.py',EDITION,products=[S/(EDITION+'-parts')/'parts.json'])
    if not (Q/'geometry.json').exists():
        sp.run([sys.executable,'dissection.py'],cwd=BASE,check=True)
        master.save(Q/'geometry.json',master.load(S/'geometry.json'))
    if not (Q/'registration.json').exists():
        master.save(Q/'registration.json',master.load(S/'registration.json'))
    print('Complete',round(time.monotonic()-START,2),flush=True)

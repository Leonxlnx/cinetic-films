"""One gated review of the final encoded release and its source checks."""
from pathlib import Path
import sys,subprocess,time,json
D=Path(__file__).resolve().parents[1]
ROOT=D.parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from master import hash_file,current_score,inspect,TAKES
from conform import POINTS
from argparse import ArgumentParser

def audit():
    path=D/'final.mp4'
    inspect(path,1920,2850,True)
    receipt=None
    for p in (D/'out/batches').glob('master-*/result.json'):
        r=json.loads(p.read_text('utf8'))
        if r['sha256']==hash_file(path):
            receipt=r;break
    assert receipt and current_score(),'The master or score has changed.'
    assert receipt['score']==hash_file(D/'out/mix.wav')
    assert receipt['poster_sha256']==hash_file(D/'poster.jpg')
    assert receipt['boundaries']==TAKES
    print('Release receipts',p,receipt['sha256'],flush=True)
def run(script,*args,critical=True):
    guard.budget(D);start=time.monotonic()
    proc=subprocess.run([sys.executable,'-X','utf8',str(script),*map(str,args)],cwd=ROOT,check=critical)
    print(script,proc.returncode,round(time.monotonic()-start,1),'seconds',flush=True)
    return proc.returncode
if __name__=='__main__':
    tests=sys.argv[1:] or ['audit','review','audio','compare','board','geometry','roundtrip']
    if 'audit' in tests:audit()
    fail=[]
    if 'review' in tests:
        args=['projects/notion/final.mp4','--out','projects/notion/prev/review','--minimum','40','--fps','60',
              '--seconds','47.5','--size','1920x1080','--web','--max-peak','-1.2','--strict-cadence','--auto','--html',
              '--cues','projects/notion/cues.json','--radius','4','--width','288','--frame',*POINTS]
        for frame in [883,1003,1106,1312,1467,1701,1792,2565,2581,2611]:
            args+=['--detail',frame,*POINTS[frame]]
        if run('cinetic-studio/scripts/review.py',*args,critical=False):fail.append('review')
    if 'audio' in tests and run(D/'matches.py',critical=False):fail.append('audio')
    if 'compare' in tests and run(D/'conform.py',critical=False):fail.append('compare')
    if 'board' in tests and run(D/'board.py','final.mp4','--out','prev/final-board.jpg','--width','352',critical=False):fail.append('board')
    if 'geometry' in tests:
        if run(D/'checks.py',critical=False):fail.append('geometry')
    if 'roundtrip' in tests and run(D/'cache/prove_join.py',critical=False):fail.append('roundtrip')
    if fail:raise SystemExit('Inspect '+', '.join(fail))

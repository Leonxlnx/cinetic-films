"""Run a board, timing correlation and Cinetic Studio review on a whole film.
Usage from the project directory
    python tests/audit.py final.mp4 final
For the shared workstation, follow the queue command in README.md.
"""
from pathlib import Path
import sys,re,subprocess as sp,argparse,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from clockwork import FPS,FRAMES
import proof
import decoded
from paths import ROOT,C,F

KEYS=(.23,1.04,3.54,5.56,6.37,9.21,11.86,14.26,16.42,18.55,19.37,21.88,
      25.82,27.56,30.18,33.34,38.39,40.93,43.67,46.76,48.26,50.21,53.42,54.95,
      55.16,57.56,62.2,65.35,69.14,72.04,74.9,76.34,78.55,81.89,83.82,86.79,
      88.13,89.79,90.68,91.87,93.21,95.1)
def audit(movie,label,board_size,alternate=False):
    assert movie.resolve().is_relative_to(ROOT)
    assert re.fullmatch('[a-zA-Z0-9_-]+',label)
    width=next(s['width'] for s in master.probe(movie) if s['codec_type']=='video')
    master.check_video(movie,FRAMES,width,True)
    timing_error=master.verify_pts(movie,FRAMES)
    print(f'Verified {FRAMES} presentation times. Maximum error {timing_error:.8f} s',flush=True)
    sheet=F/(label+'.jpg')
    proof.board(movie,sheet,KEYS,board_size,3,label.upper())
    print('Overview',sheet,flush=True)
    if not alternate:
        decoded.inspect(movie,C/('decoded-'+label+'.json'))
        marks=json.loads((ROOT/'contacts.json').read_text(encoding='utf8'))
        rows=json.loads((C/f'matches-{label}.json').read_text(encoding='utf8'))
        actions=sorted([*marks,*rows],key=lambda q:q['frame'])
        markers=C/f'actions-{label}.json'
        markers.write_text(json.dumps(actions,indent=2),encoding='utf8')
    review=ROOT.parents[1]/'cinetic-studio'/'scripts'/'review.py'
    command=[sys.executable,str(review),str(movie),'--minimum','40','--size',f'{width}x{width*9//16}',
             '--fps','60','--web','--max-peak','-1.2','--strict-cadence','--auto','--html','--radius','5',
             '--width','256','--out',str(C/('qc-'+label))]
    if not alternate:command+=['--cues',str(markers)]
    if width==1920:
        command+=['--detail','1390','964','235','--detail','2628','1190','422',
                  '--frame','0',*[str(n) for n in master.CUTS[1:-1]],str(FRAMES-1)]
    return sp.run(command).returncode
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('movie',type=Path)
    args.add_argument('label')
    args.add_argument('--size',type=int,default=416)
    args.add_argument('--compare',nargs='+',default=[])
    args.add_argument('--alternate-score',action='store_true',help='Omit original sound matches and cue sheet when the audio changes')
    a=args.parse_args()
    rc=audit(ROOT/a.movie,a.label,a.size,a.alternate_score)
    if a.compare:
        sp.run([sys.executable,str(ROOT/'tests'/'passages.py'),*a.compare],check=True)
    sys.exit(rc)


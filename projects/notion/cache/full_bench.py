"""One serial queue slot for the scored proxy review and latest hard passages."""
from pathlib import Path
import sys,time,subprocess
here=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(here.parent),str(here)]
import guard
guard.gentle()
from batch_review import study,details,proof,shutter,beat,number
study.update({'amber':(3.21,4.06,[5.42,5.50,5.62,5.73,5.82,5.89,5.96,6.,6.04,6.08,6.17,6.24,6.33,6.48,6.57,6.78]),
              'slide':(20.37,22.94,[35.52,35.86,36.16,36.43,36.76,37.14,37.48,37.84,37.99,38.04,38.22,38.46,38.72,39.12,39.36,39.79]),
              'vault':(35.85,37.62,[62.6,62.89,63.14,63.28,63.41,63.55,63.73,63.89,64.04,64.17,64.33,64.52,64.71,64.88,65.06,65.42]),
              'cord':(42.24,44.34,[73.73,73.95,74.19,74.4,74.55,74.77,74.9,75.,75.13,75.2,75.29,75.42,75.84,75.92,76.1,76.8])})
details.update({'amber':[(6.,960,540),(6.13,714,525)],'slide':[(38.,978,265)],
                'vault':[(63.95,675,295),(64.65,777,833)],'cord':[(74.54,1694,670),(74.9,1077,482),(75.13,1111,402),(75.36,1030,383),(75.92,957,423)]})
def run(script,*args,critical=True):
    guard.budget(here)
    x=subprocess.run([sys.executable,'-X','utf8',str(here/script),*map(str,args)],check=critical)
    if x.returncode:print('Please inspect',script,x.returncode,flush=True)
if __name__=='__main__':
    tests=sys.argv[1:] or ['review','score','geometry','amber','slide','vault','cord']
    if 'review' in tests:
        run('board.py','prev/v03.mp4','--out','prev/v03-board.jpg','--width','304')
        run('../../cinetic-studio/scripts/review.py','projects/notion/prev/v03.mp4','--out','projects/notion/prev/v03-review',
            '--minimum','40','--seconds','47.5','--fps','60','--size','832x468','--max-peak','-1.2','--web','--strict-cadence',
            '--auto','--html','--radius','3','--width','214','--cues','projects/notion/cache/wave3b/cues.json','--frame',
            214,557,883,1003,1106,1134,1312,1472,1538,1654,1792,2032,2203,2375,2503,2565,2611,critical=False)
    if 'score' in tests:
        run('score.py')
    if 'geometry' in tests:
        run('checks.py',critical=False)
        run('cache/boundaries.py','--high',critical=False)
    for name in (n for n in tests if n in study):
        start,end,stamps=study[name]
        count=sum(shutter(beat(i/60.)) for i in range(round(start*60),round(end*60)))
        print(f'{name} proof | {count} exposures',flush=True)
        started=time.monotonic()
        run('render.py','--high','--width','1920','--fps','60','--start',start,'--end',end,
            '--samples','0','--crf','14','--score','out/mix.wav','--out',f'prev/{name}4.mp4')
        print(f'{name} duration {time.monotonic()-started:.1f} s',flush=True)
        try:proof(name,4)
        except Exception as reason:print('Inspection issue',name,reason,flush=True)


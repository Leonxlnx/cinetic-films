"""One queue slot, three very different moves. Inspect previous tests."""
from pathlib import Path
import sys,time,subprocess
here=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(here.parent),str(here)]
import guard
guard.gentle()
from batch_review import study,proof,shutter,beat
def inspect(name):
    try:proof(name)
    except Exception as reason:print('Inspection issue',name,reason,flush=True)
if __name__=='__main__':
    for name in ['pencil','boards','ticket']:inspect(name)
    for name in ['deck','wink','tow']:
        start,end,_=study[name]
        guard.budget(here)
        print(f'{name} proof |',sum(shutter(beat(i/60.)) for i in range(round(start*60),round(end*60))), 'exposures',flush=True)
        started=time.monotonic()
        subprocess.run([sys.executable,'-X','utf8',str(here/'render.py'),'--high','--width','1920','--fps','60',
            '--start',str(start),'--end',str(end),'--samples','0','--crf','14','--score','out/mix.wav','--out',f'prev/{name}3.mp4'],check=True)
        print(f'{name} duration {time.monotonic()-started:.1f} s',flush=True)
        inspect(name)


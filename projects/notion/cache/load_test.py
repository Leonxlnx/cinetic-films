"""One queue slot, three very different moves. Count the adaptive shutter samples."""
from pathlib import Path
import sys,time,subprocess
here=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(here.parent),str(here)]
import guard
guard.gentle()
if __name__=='__main__':
    report=subprocess.run([sys.executable,'-X','utf8',str(here/'cache'/'compare_review.py')])
    if report.returncode:print('Please inspect the interface script', flush=True)
    for name,start,end in [('pencil',0,3.8),('boards',25.75,29.75),('ticket',42.15,44.6)]:
        guard.budget(here)
        print(f'{name} proof',flush=True)
        started=time.monotonic()
        subprocess.run([sys.executable,'-X','utf8',str(here/'render.py'),'--high','--width','1920','--fps','60',
            '--start',str(start),'--end',str(end),'--samples','0','--crf','14','--score','out/mix.wav','--out',f'prev/{name}3.mp4'],check=True)
        print(f'{name} duration {time.monotonic()-started:.1f} s',flush=True)


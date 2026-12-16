"""One queue slot, two registered edits of the same handoff."""
from pathlib import Path
import sys,time,subprocess
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here.parent))
import guard
guard.gentle()
if __name__=='__main__':
    for name,args,audio in [('context',[],'out/mix.wav'),('direct',['--direct'],'cache/wave2b/mix.wav')]:
        guard.budget(here)
        print(f'{name} proof',flush=True)
        started=time.monotonic()
        subprocess.run([sys.executable,'-X','utf8',str(here/'render.py'),'--high','--width','1920','--fps','60',
            '--start','14.45','--end','20.95','--samples','0','--crf','14','--score',audio,'--out',f'prev/{name}1.mp4',*args],check=True)
        print(f'{name} duration {time.monotonic()-started:.1f} s',flush=True)


from pathlib import Path
import sys,subprocess
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
name=sys.argv[1]
variant=int(sys.argv[2])
def job(script,*args):
 guard.budget(D)
 subprocess.run([sys.executable,'-X','utf8',str(D/script),*map(str,args)],check=True)
if 'sound' not in sys.argv:
 job('expose.py','--shot','dining','--start',0,'--end',525,'--width',800,'--variant',variant,'--shutter',2,'--out',f'cache/{name}.mp4')
job('score.py',name,variant)
job('cache/mobile.py',name)

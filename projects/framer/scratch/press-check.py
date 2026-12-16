"""Run the independent join comparison in the first ticket if it fits."""
from pathlib import Path
import sys,time,subprocess
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent))
import guard
guard.gentle()
if __name__=='__main__':
    start=time.monotonic()
    name='rift-master'
    folder=root/'scratch'/(name+'-proof')
    if not (folder/'audio'/'matches.json').exists():
        subprocess.run([sys.executable,str(root/'verify.py'),name,'--movie',str(root/'scratch'/'rift-flex.mp4'),'--audio'],check=True)
    elapsed=time.monotonic()-start
    if elapsed<81. and not (folder/'controls'/'absolute.json').exists():
        subprocess.run([sys.executable,str(root/'verify.py'),name,'--control'],check=True)
    else:print('First proof complete at',round(elapsed,2),flush=True)

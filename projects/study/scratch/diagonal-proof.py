"""Film the replacement edge, test the cut in motion and compare the mix."""
from pathlib import Path
import sys,time,subprocess
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent))
import guard
guard.gentle()
if __name__=='__main__':
    a=time.monotonic()
    frames=[2187,2188,2189,2190,2194,2197,2202,2206,2209,2213,2215,2219,2225,2231]
    subprocess.run([sys.executable,str(root/'scratch'/'native.py'),'print-c','--cap','36',
                    '--frames',*map(str,frames)],check=True)
    time_left=207.-(time.monotonic()-a)
    name='theorem-d'
    if time_left>24.:
        subprocess.run([sys.executable,str(root/'master.py'),name,'--cap',str(time_left),
                        '--quality','1','--width','960','--crf','13'],check=True)
    if time.monotonic()-a<159. and (root/'scratch'/(name+'.mp4')).exists():
        subprocess.run([sys.executable,str(root/'verify.py'),name,'--audio'],check=True)

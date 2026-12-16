"""A bounded proof ticket. Follow the three short listening tests with as
many complete native frame comparisons as the remaining budget permits.
"""
from pathlib import Path
import sys,time,subprocess
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent))
import guard
guard.gentle()
if __name__=='__main__':
    a=time.monotonic()
    stamp=root/'scratch'/'audio-b'/'listen.json'
    if not stamp.exists():
        subprocess.run([sys.executable,str(root/'scratch'/'foil.py')],check=True)
    time_left=212.-(time.monotonic()-a)
    if time_left>13.:
        subprocess.run([sys.executable,str(root/'scratch'/'native.py'),'print-a','--cap',str(time_left)],check=True)

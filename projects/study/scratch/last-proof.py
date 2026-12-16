"""Native press check, then an internal moving cut in the same queue slot."""
from pathlib import Path
import sys,time,subprocess
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent))
import guard
guard.gentle()
if __name__=='__main__':
    a=time.monotonic()
    frames=[2187,2188,2190,1873,1169,1174,2282,2289,274,265,311,331,338,2314,
            1091,1095,1110,1117,1126,1519,1520,701,702,1112,1159,1395,1396,1431,
            2189,312,319,779,792,1884,1897,1898,397,403,420,469,1198,2303,2304]
    subprocess.run([sys.executable,str(root/'scratch'/'native.py'),'print-b','--cap','46',
                    '--frames',*map(str,frames)],check=True)
    time_left=219.-(time.monotonic()-a)
    if time_left>24.:
        subprocess.run([sys.executable,str(root/'master.py'),'theorem-c','--cap',str(time_left),
                        '--quality','1','--width','960','--crf','13'],check=True)

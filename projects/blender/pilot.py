"""Assemble the first native cut and synchronize supporting geometry caches."""
from pathlib import Path
import subprocess,sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
if __name__=='__main__':
    guard.budget(P,10)
    path=P/'proofs'/'iris-trial'/'cut.mp4'
    if not path.exists():
        subprocess.run([sys.executable,str(P/'mix.py'),'iris-trial','493','1025'],check=True,cwd=P)
    if not (path.parent/'sheet.jpg').exists():
        subprocess.run([sys.executable,str(P/'studycut.py'),'proofs/iris-trial/cut.mp4','iris-trial',
                        '493-521-4','530','534','542','550','555','569','575','599','616','621','631',
                        '642','656','657','682','698','714','738','739','775','779','780','793','806',
                        '831','851','866','884','903','939','948','966','984','1017','1024',
                        '-s','493','-w','303','-c','6'],check=True,cwd=P)
    if not (P/'source'/'bevel-evaluated.npz').exists():
        subprocess.run([sys.executable,str(P/'setup_tools.py')],check=True,cwd=P)


"""Second pass over the upper and lower prints and their moving surfaces."""
from device import *
import subprocess as sp
CASES=['from tiptest import compare;compare(styles=(0,2,3,4),tag="tip-second")',
       'from dotcheck import compare;compare(tag="dot-second")',
       'from wetgrid import compare;compare(variants=(0,3,4,5),tag="wetgrid2")',
       'from printcheck import compare;compare(tag="print-final",options=[(0,0,"A"),(0,2,"C")])']
if __name__=='__main__':
    for call in CASES:
        budget(ROOT)
        sp.run([sys.executable,'-c',call],cwd=str(ROOT),check=True)

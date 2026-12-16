from pathlib import Path
import sys,subprocess
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from common import *
review=Path(__file__).resolve().parents[3]/'cinetic-studio'/'scripts'/'review.py'
target=Path(sys.argv[1]).resolve()
w=sys.argv[2]
extras=sys.argv[3:]
directory=S/(target.stem+'-check')
subprocess.run([sys.executable,str(review),str(target),'--minimum','40','--size',w,'--fps','60','--max-peak','-1','--auto','--html','--cues',str(ROOT/'cues.json'),'--out',str(directory),'--width','264',*extras],check=True)

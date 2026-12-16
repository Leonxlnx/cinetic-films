"""One ticket. Finish the time-sensitive Study review before Rift."""
from pathlib import Path
import sys,subprocess
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent))
import guard
guard.gentle()
subprocess.run([sys.executable,str(root.parent/'study'/'scratch'/'draft.py'),
                'theorem-b','-w','960','-q','1','--cap','597'],check=True)

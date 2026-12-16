"""A single bounded ticket produces the jacket and remaining RIFT chapters."""
from pathlib import Path
import sys,subprocess
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent))
import guard
guard.gentle()
if not (root/'poster.jpg').exists():
    subprocess.run([sys.executable,str(root/'poster.py')],check=True)
subprocess.run([sys.executable,str(root/'master.py'),'rift-master','--cap','650'],check=True)

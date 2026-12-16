"""One queue slot for the selector timing and the glass lighting boards."""
from pathlib import Path
import runpy,subprocess,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
for filename in ('selector_compare.py','glass_looks.py'):
    budget(ROOT)
    subprocess.run([sys.executable,str(ROOT/filename)],check=True)

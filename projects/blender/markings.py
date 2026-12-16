import sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
guard.budget(P,10)
import letters
letters.prepare()
print(letters.atlas())


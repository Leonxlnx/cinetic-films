"""Local production bootstrap. Call before importing numerical libraries."""
from pathlib import Path
import os,sys,datetime
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
guard.budget(P,10)
os.chdir(P)
def heartbeat():
    guard.budget(P,10)
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
if __name__=="__main__":
    print(heartbeat(),guard.report(P))

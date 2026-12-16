"""Small diagnostic. Wall and process time are measured separately in the shared queue."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from atlas import Sheet
from ray import *
from time import process_time,perf_counter


def profile():
    guard.budget(ROOT,10)
    s=Sheet()
    c=s.start()
    current=[0,0]
    def elapsed(label=""):
        now=perf_counter(),process_time()
        if label:
            print(label, "%6.2f ms wall, %6.2f CPU" % tuple((t-b)*1000 for t,b in zip(now,current)),flush=True)
        current[:]=now
    elapsed()
    p=Place(120,8,2.24)
    p.enter(c)
    rect(c,-1,8,751,483,ink(0,.29,blur=9),27)
    rect(c,0,2,750,477,ink(0,.20,blur=2.2),27)
    c.restore()
    elapsed("soft shadow")
    begin(c,p,shadow=False)
    elapsed("opaque front")
    search(c,"left")
    elapsed("query")
    row(c,107,"Left Half","Window Management",selection=1)
    elapsed("highlight")
    actions(c,"Open Command")
    elapsed("floating controls")
    finish(c)
    elapsed("edge")
    for p in (Place(468,384,4.46),Place(120,9,2.24)):
        command(s.start(),p,"left","left",shadow=False)
        elapsed("complete query no shadow")
        command(s.start(),p,"left","left")
        elapsed("complete with shadow")
    for k in range(3):
        q=words("A launcher for your Mac",146)
        q.draw(s.start())
    elapsed("headlines x3")


if __name__=="__main__":
    profile()

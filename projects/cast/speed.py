"""Tiny queue profile of compositing paths, no exported frames."""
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
import cv2,numpy as np
cv2.setNumThreads(1)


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
    rect(c,0,0,W,H,ink(PAPER))
    elapsed("rect")
    rect(c,0,0,W,H,ink(WHITE,.28))
    elapsed("alpha")
    rect(c,0,0,W,H,ink(PAPER),36)
    elapsed("roundrect")
    z=Sheet()
    z.c.clear(0)
    rect(z.c,480,334,1920,1080,ink(RED),20)
    img=z.s.makeImageSnapshot()
    elapsed("new plate")
    c.drawImage(img,0,0)
    elapsed("straight blit")
    c.drawImage(img,20.23,10)
    elapsed("fractional blit")
    c.drawImage(img,20.23,10,skia.SamplingOptions(skia.FilterMode.kLinear))
    elapsed("fractional smooth")
    np.copyto(s.a,z.a)
    elapsed("numpy copy")
    shift=np.float32([[1,0,20.23],[0,1,10]])
    a=cv2.warpAffine(z.a,shift,(W,H),flags=cv2.INTER_LINEAR)
    elapsed("warp")
    alpha=cv2.cvtColor(255-a[...,3],cv2.COLOR_GRAY2BGRA)
    alpha[:,:,3]=0
    elapsed("alpha lift")
    cv2.multiply(s.a,alpha,dst=s.a,scale=1/255)
    cv2.add(s.a,a,dst=s.a)
    elapsed("blend")
    q=words("A launcher for your Mac",146)
    for k in range(3):q.draw(c)
    elapsed("headlines x3")
    import benchmark
    benchmark.profile()


if __name__=="__main__":
    profile()

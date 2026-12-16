"""Small art comparisons driven by the full 60 Hz preview screening."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import cv2,numpy as np
cv2.setNumThreads(1)
from proofplates import compact
from plates import led,syntax,save_open
from memory import search_snippet
from again import shift_stage
from ink import argb,BLACK
from purity import draw
from exposure import Camera
from encode import current,write_json
from qc import image_at
from preflight import registration,copy_check,handoff,logos,clocks


def printed(c,t,method):
    c.clear(argb(BLACK))
    led(c,t)
    save_open(c,t)
    for i in range(2):syntax(c,t,i,method)


def departure(c,t,light):
    shift_stage(c,t,"press",light)


def studies():
    compact("stage",["center","above"],[1235,1241,1244,1246,1247,1248,1249,1250],
            search_snippet,(0,260,1920,819),244,focus=(1248,))
    compact("pressure",["inside","lips","cover"],[1504,1506,1508,1510,1513,1516,1518,1521],
            printed,(183,407,1737,881),236,focus=(1518,))
    compact("depart",["flat","ink","hood"],[2245,2248,2249,2250,2251,2252,2253,2254],
            departure,(0,0,1583,795),222,focus=(2250,))


def read_quality():
    # The artwork at these five positions is the same in these two revisions.
    # Measure signal loss at edges in areas that survive grading.
    tests={
        "open-proof":[(149,120,392,687,697),(191,141,393,1773,683)],
        "answer-proof":[(1879,811,389,1150,843),(1932,411,288,1531,914),(1943,296,344,1698,882)]
    }
    cam=Camera(draw=draw)
    notes=[]
    linear=np.array([.2126,.7152,.0722],np.float32)
    for name,cases in tests.items():
        path,m=current(name)
        for f,l,t,r,d in cases:
            guard.budget(ROOT,10)
            before=cam.frame(f)[t:d,l:r,2::-1].astype(np.float32)
            after=image_at(path,m,f-m["first"],rgb=True)[0][t:d,l:r].astype(np.float32)
            y=before@linear
            delta=np.abs(y-(after@linear))
            edges=(np.abs(cv2.Sobel(y,cv2.CV_32F,1,0))+np.abs(cv2.Sobel(y,cv2.CV_32F,0,1)))>50
            detail=delta[edges]
            metrics={"frame":f,"pixels":int(detail.size),
                     "edge_p50":round(float(np.median(detail)),2),
                     "edge_p95":round(float(np.percentile(detail,95)),2),
                     "edge_p99":round(float(np.percentile(detail,99)),2),
                     "y_psnr":round(float(20*np.log10(255/np.sqrt((delta**2).mean()))),2)}
            print(metrics,flush=True)
            notes.append(metrics)
    write_json(ROOT/"review"/"codec-edge.json",notes)


if __name__=="__main__":
    copy_check()
    registration()
    handoff()
    logos()
    clocks()
    studies()
    read_quality()

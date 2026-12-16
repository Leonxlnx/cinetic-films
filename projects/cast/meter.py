"""Independent, widely separated exposures for optical and CPU measurements.
A single compact private plate. No motion files.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,time,cProfile,pstats,math
from PIL import Image,ImageDraw
from exposure import Camera,plan,resting,signature_film
import cv2
cv2.setNumThreads(1)
import numpy as np


POSES=(90,146,346,405,601,663,736,913,929,1162,1371,1460,1621,1636,1865,1934,2054,2258,2371,2582)


def main(key):
    guard.budget(ROOT,10)
    folder=ROOT/"review"
    capture=Camera(1920,1080,"master",lambda c,t:signature_film(c,t,mode="leaflet"))
    guard.budget(ROOT,10)
    gallery=Image.new("RGB",(5*309+8,4*191+8),(44,44,44))
    labels=ImageDraw.Draw(gallery)
    info={}
    for i,f in enumerate(POSES):
        guard.budget(ROOT,10)
        before=time.perf_counter(),time.process_time()
        profile=cProfile.Profile()
        profile.enable()
        art=capture.frame(f)
        profile.disable()
        end=time.perf_counter(),time.process_time()
        data=pstats.Stats(profile)
        def describe(own=True):
            which=2 if own else 3
            entries=[(v[which],n,v) for n,v in data.stats.items()]
            entries.sort(reverse=True)
            out=[]
            for total,(name,line,scope),stats in entries[:12]:
                obj=scope if name=="~" else Path(name).name+" "+scope
                out.append([round(total,4),obj,stats[1]])
            return out
        lens=plan(f)
        info[f]=dict(wall=round(end[0]-before[0],4),cpu=round(end[1]-before[1],4),exposure=lens.__dict__,
                     own=describe(True),tree=describe(False))
        print(f,lens.samples,info[f]["cpu"],info[f]["own"][0],flush=True)
        col=8+(i%5)*309
        row=8+(i//5)*191
        small=cv2.resize(art,(301,169),interpolation=cv2.INTER_AREA)
        gallery.paste(Image.fromarray(small[:,:,:3][:,:,::-1]),(col,row))
        labels.text((col+1,row+170),f"{f}     x {lens.samples}    {round(lens.shutter*360)} deg",fill=(209,209,211))
    gallery.save(folder/(key+".jpg"),quality=96,subsampling=0)
    (folder/(key+".json")).write_text(json.dumps(info,indent=2),"utf8")


if __name__=="__main__":
    main(sys.argv[1] if len(sys.argv)>1 else "contact-cost")

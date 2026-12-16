"""Independent still comparisons, native plate details and motion cost samples.
No movie writer or cadence renderer is involved.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import time,json
from exposure import *
from PIL import Image,ImageDraw
from proofplates import compact
from yardstick import calc


def trials():
    compact("contact",["soft","imprint","rush"],[1924,1927,1929,1931,1933,1935,1938],
            lambda c,t,o:signature_film(c,t,mode=o),(222,389,1698,882),238,focus=[1929,1933])
    compact("long_contact",["soft","imprint","rush"],[2362,2366,2369,2372,2376,2380,2384],
            lambda c,t,o:signature_film(c,t,mode=o),(148,508,1772,996),238)


def proof():
    # A single small ROI in each of four widely separated situations.
    entries=[
        (90,(661,437),"the physical heading"),
        (147,(201,399),"g to signature"),
        (1000,(181,622),"the older copy"),
        (1930,(922,419),"a lower-case a in flight"),
    ]
    width,height=460,251
    phases=("point","master","wide")
    out=Image.new("RGB",(len(phases)*(width+8)+8,len(entries)*(height+31)+8),(42,42,42))
    labels=ImageDraw.Draw(out)
    times=[]
    lens=Camera()
    for i,(f,(x,y),label) in enumerate(entries):
        guard.budget(ROOT,10)
        for j,mode in enumerate(phases):
            lens.quality=mode
            exposure=plan(f,1.,mode)
            a=time.perf_counter()
            n=lens.draws
            pic=lens.frame(f)
            cost=round(time.perf_counter()-a,4)
            count=lens.draws-n
            assert np.all(pic[:,:,3]==255)
            view=Image.fromarray(np.ascontiguousarray(pic[y:y+height,x:x+width,2::-1]))
            left=8+j*(width+8)
            top=8+i*(height+31)
            out.paste(view,(left,top))
            title=f"{f}   {label}   ·   {mode}  {exposure.samples}  {round(exposure.shutter*360)} degrees"
            labels.text((left+4,top+height+6),title,fill=(207,209,211))
            times.append([f,mode,cost,count])
            print(f,mode,"time",cost,"samples",count,flush=True)
    out.save(ROOT/"review"/"exposure.jpg",quality=97,subsampling=0)
    (ROOT/"review"/"exposure-speed.json").write_text(json.dumps(times),"utf8")


if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="wings":
        compact("wing",["soft","spool","leaflet"],[1925,1928,1930,1932,1934,1936,1940],
            lambda c,t,o:signature_film(c,t,mode=o),(222,389,1698,882),238,focus=[1932,1934])
        compact("second_wing",["soft","spool","leaflet"],[2362,2366,2369,2372,2376,2380,2384],
            lambda c,t,o:signature_film(c,t,mode=o),(148,508,1772,996),238)
        calc()
        lens=Camera()
        for f in (90,147,1000,1930):
            guard.budget(ROOT,10)
            t=time.perf_counter()
            pic=lens.frame(f)
            print(f,"master",round(time.perf_counter()-t,4),flush=True)
            if f==147:lens.sheet.save("review/brand-relay.png")
        print(lens.draws,flush=True)
    else:
        calc()
        trials()
        proof()

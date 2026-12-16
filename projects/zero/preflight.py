"""Sparse checks of foreground contrast and contact on original stills."""
from pathlib import Path
import math,sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from vector import move,bell
from experience import layout,finished_pose,live_phase
from site_art import intro,slider
from garden import Garden
from stage import Stage

def light(x):
    rgb=x.astype(np.float32)/255
    val=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    return (.0722*val[:,0]+.7152*val[:,1]+.2126*val[:,2])

def review(tag):
    out=P/'review'
    guard.budget(P,10)
    r=Garden(1920,1080,3,cached=True)
    words=Stage(1920,3)
    sheets=[]
    values=[]
    try:
        # Keep the header and range separate. The areas not carrying
        # type do not contribute to any of the readings below.
        for k in (1884,1999,2037,2067,2077,2091,2118,2193,2258,2323):
            guard.budget(P,10)
            p=finished_pose(k)
            p.dusk=1.-.78*bell(2018.,60.,k)
            plate=r.render(p)
            top=words.begin(k)
            top.clear(0)
            w,scale,v=layout(k)
            with move(top,960.-w*.5,0.,scale):
                intro(top,v,True)
                slider(top,v,live_phase(k))
            alpha=words.buf[:,:,3]
            mask=(alpha>=237)&(words.buf[:,:,1]>=224)
            flat=words.buf[:,:,:3]+np.rint((1.-alpha[:,:,None]/np.float32(255.))*plate).astype(np.uint8)
            row=[]
            datum=dict(frame=k)
            for x,y,width,height,name in (
                (int(960-w*.5+scale*v.side)-9,int(scale*v.head)-25,196,50,'title'),
                (int(960+w*.5-scale*v.side)-202,int(scale*v.head)-25,212,50,'notes'),
                (int(960.-w*.5+scale*v.dot(live_phase(k)))-90,int(scale*v.base)-74,180,50,'readout')):
                region=(slice(y,y+height),slice(x,x+width))
                text=mask[region]
                if not text.any():raise ValueError((k,name))
                bg=light(plate[region][text])
                a=alpha[region][text].astype(np.float32)
                subject=np.clip(words.buf[region][text][:,:3].astype(np.float32)*255./a[:,None],0.,255.)
                fg=light(subject)
                ratio=(fg+.05)/(bg+.05)
                low,mid,high=np.percentile(ratio,[5,50,95])
                datum[name]=[round(float(n),2) for n in (low,mid,high)]
                sample=flat[region]
                frame=cv.copyMakeBorder(sample,4,22,4,4,cv.BORDER_CONSTANT,value=(30,28,30))
                cv.putText(frame,f'{k}  {low:.2f}  {mid:.2f}',(9,69),cv.FONT_HERSHEY_SIMPLEX,.42,(231,231,231),1,cv.LINE_AA)
                row.append(frame)
            print(datum,flush=True)
            values.append(datum)
            sheets.append(np.hstack(row))
    finally:r.close();words.close()
    cv.imwrite(str(out/(tag+'-light.png')),np.vstack(sheets))
    (out/(tag+'-light.json')).write_text(json.dumps(values,indent=2))

if __name__=='__main__':
    tag=sys.argv[1]
    review(tag)
    if '--coarse' in sys.argv:
        from still_review import take
        for variant in ('A','B'):
            take(tag+'-'+variant,[1316,1325,1333],1440,2,'sequence',variant)
    if '--pin' in sys.argv:
        from still_review import take
        from registration import image_checks
        take(tag,[430,431,524,562,595,596])
        image_checks(tag)
    if '--chart' in sys.argv:
        import spacing
        from milestones import record
        record()

"""Check actual pointer ink clearance in the local interaction panel."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import prototype as p
from types import SimpleNamespace
import json
scale=3
size=(252*scale,320*scale)
def layer():
    w,h=size
    info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    a=np.zeros((h,w,4),np.uint8)
    s=sk.Surface.MakeRasterDirect(info,a,w*4)
    c=s.getCanvas();c.scale(scale,scale)
    return a,s,c

@lru_cache(10)
def mask(key):
    a,s,c=layer()
    def value(label,x,y,fs=11.28):
        txt(c,label,x,y-.05,fs,TEXT,'Text',-.006,0.)
    for j,(name,text) in enumerate([('Trigger','On click'),('Action','Navigate to'),('Destination','Ace')]):
        y=63+32*j
        value(name,14,y,11.2);value(text,99,y)
    value('Animation',14,174,11.2)
    if key=='instant':value('Instant',99,174)
    elif key=='menu':
        for j,q in enumerate(('Instant','Dissolve','Smart animate','Move in','Move out')):
            value(q,110,175.7+24*j+(6 if j>2 else 0),11.5)
    else:
        value('Smart animate',99,174)
        value('Curve',14,206,11.2)
        value('Ease out',99,206)
        value('Duration',14,238,11.2)
        value(key,118,238,11.3)
    return cv.distanceTransform((a[:,:,3]<128).astype(np.uint8),cv.DIST_L2,5)/scale

def probe():
    none=lambda *a,**q:None
    p.canvas=none;p.interaction=none;p.connection=none;p.panel=none
    a,s,c=layer()
    store=[];read=[]
    def capture(g,cam,b,clicks,pos,u=1.,held=None):
        key='instant' if b<27. else 'menu' if b<30. else '300ms' if b<33.14 else '9' if b<33.43 else '90' if b<33.64 else '900' if b<34.24 else '900ms'
        x,y=(pos[0]-p.MOD_X)/p.MOD_SCALE,(pos[1]-p.MOD_Y)/p.MOD_SCALE
        c.clear(0)
        p.cursor(c,x,y,u*.99/p.MOD_SCALE,b,clicks,held)
        pixels=a[:,:,3]>150
        if not pixels.any():return
        nearest=float(np.min(mask(key)[pixels]))
        f=round(b*B*FPS)
        store.append((key,f,round(nearest,2),round(nearest*p.MOD_SCALE*cam.z,2),round(x,2),round(y,2)))
        for text,yy,sz in [('On click',63,11.28),('Navigate to',95,11.28),('Ace',127,11.28),('Smart animate',224 if key=='menu' else 174,11.5 if key=='menu' else 11.28),('900ms',238,11.3)]:
            if text=='Smart animate' and key=='instant':continue
            if text=='900ms' and key!='900ms':continue
            _,top=cam.at(p.MOD_X,p.MOD_Y+p.MOD_SCALE*yy)
            path,w,em=shape(text,'Text',-.006)
            h=path.computeTightBounds().height()/em*sz*cam.z*p.MOD_SCALE
            if top-.6*h<54 or top+.6*h>1026:continue
            read.append((text,f,h*360/1920.))
    p.pulse_click=capture
    for i in range(675,1013):
        if i%24==0:guard.budget(ROOT)
        b=i/(B*FPS)
        p.detail(SimpleNamespace(c=None,fg=None,center=b),b)
    result={'pointer':{},'mobile':{}}
    for key in dict.fromkeys(z[0] for z in store):
        row=min([e for e in store if e[0]==key],key=lambda q:q[2])
        result['pointer'][key]=dict(frame=row[1],gap_ui_px=row[2],gap_gate_px=row[3],pos=row[4:])
    for name in dict.fromkeys(z[0] for z in read):
        rows=[e for e in read if e[0]==name]
        result['mobile'][name]=dict(start=rows[0][1],end=rows[-1][1],seconds=round(len(rows)/FPS,2),max_visible_height=round(max(e[2] for e in rows),2))
    t=json.dumps(result,indent=2)
    (S/'trigger-clearance.json').write_text(t)
    print(t)
if __name__=='__main__':probe()

"""Compare the two sides at the same instant to separate seam error from velocity."""
from pathlib import Path
import math,sys,subprocess as sp
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
if '--test' in sys.argv:
    import taro_revision
    sys.modules['taro']=taro_revision
    import calendar_revision
    sys.modules['calendar_ui']=calendar_revision
    import book_revision
    sys.modules['book']=book_revision
    import desk_revision
    sys.modules['desk']=desk_revision
    import signoff_revision
    sys.modules['signoff']=signoff_revision
    import finale_revision
    sys.modules['finale']=finale_revision
from cut import *
import json
def sample(s,b):
    if 16<=b<38 and not calendar_ui.turning(b):
        return ui_image(s,b,b)
    s.start();film(s,b);s.expose();return s.read()
def review(label,edges):
    high='--high' in sys.argv
    s=Press(1920 if high else 640,high)
    rows=[]
    for b in edges:
        guard.budget(D)
        a=sample(s,b-.00001);c=sample(s,b+.00001)
        delta=np.abs(a.astype('f4')-c)
        err=delta.mean(axis=-1)
        print(b,'MAE max >12%',round(float(err.mean()),2),int(err.max()),round(float((err>12).mean()*100),2),flush=True)
        for k,img in enumerate((a,c)):
            if not high:cv.imwrite(str(D/'prev'/f'edge-{label}-{b:g}-{k}.png'),img[:,:,::-1])
        heat=cv.applyColorMap(np.clip((err-5.)*5,0,255).astype('u1'),cv.COLORMAP_INFERNO)
        shot=np.hstack([a[:,:,::-1],c[:,:,::-1],heat])
        rows.append(cv.resize(shot,(1152,216),interpolation=cv.INTER_AREA))
    cv.imwrite(str(D/'prev'/f'edges-{label}.png'),np.vstack(rows))
    s.release()
if __name__=='__main__':review('gate' if '--high' in sys.argv else 'next' if '--test' in sys.argv else 'v03',(6.,16.,32.11,33.68,38.,42.68,52.,69.))


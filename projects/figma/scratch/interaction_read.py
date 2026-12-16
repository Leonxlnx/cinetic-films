"""Check the first read of the trigger and destination at thumbnail size."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import prototype as p
from types import SimpleNamespace
import controls as k
from poster import CLAY

w=368;h=207;d=8
targets=[(126.,125.,.976),(126.,96.,1.14),(126.,139.,1.31)]
times=(24.,24.67,25.29,25.88,26.64)
orig=k.Cam.mix

def compare(idx,t,c):
    tx,ty,z=targets[idx]
    def splice(self,dest,q):
        if abs(dest.z-.976)<.001:
            dest=k.Cam(p.MOD_X+tx*p.MOD_SCALE,p.MOD_Y+ty*p.MOD_SCALE,z)
            if idx:q=ramp(t,23.98,25.19)
        return orig(self,dest,q)
    k.Cam.mix=splice
    p.canvas=lambda *a,**q:None
    p.panel=lambda *a,**q:None
    p.connection=lambda *a,**q:None
    c.clear(color(0xE2E2E2))
    rr(c,0.,0.,1920.,1080.,i=0xEB7152)
    g=SimpleNamespace(c=c,fg=c,center=t)
    cam=p.detail(g,t)
    k.Cam.mix=orig
    return cam

def proof():
    sheet=np.full(((h+d)*len(targets)-d,(w+d)*len(times)-d,3),133,np.uint8)
    info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    a=np.empty((h,w,4),np.uint8)
    s=sk.Surface.MakeRasterDirect(info,a,w*4)
    c=s.getCanvas();c.scale(w/1920.,w/1920.)
    for j in range(len(targets)):
        for i,b in enumerate(times):
            guard.budget(ROOT)
            cam=compare(j,b,c)
            if i==2:
                print(j,round(cam.z*11.28*p.MOD_SCALE*w/1920.,2))
            x=(w+d)*i;y=(h+d)*j
            sheet[y:y+h,x:x+w]=a[:,:,:3]
    cv.imwrite(str(S/'trigger-crops.png'),sheet)
if __name__=='__main__':proof()

"""Check the title at 360 px and compare edge placements with the manual."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
lockups=[
('A',645,960,432,65.,960,739.,.5),
('B',645,960,432,83.,960,755.,.5),
('C',640,960,802,136.,960,383.,.5),
('D',640,960,278,136.,960,697.,.5),
('E',561,443.,836.,189.,157.,400.,0.),
('F',561,1477.,836.,189.,157.,400.,0.),
('G',561,1477.,836.,189.,960.,400.,.5),
('H',561,960.,836.,189.,960.,400.,.5),
('I',601,960.,783.,211.,960.,378.,.5)]
def orientation():
    w=400;h=225;nx=3;d=9
    info=sk.ImageInfo.Make((w+d)*nx+d,(h+d)*3+d,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    surface=sk.Surface.MakeRaster(info)
    c=surface.getCanvas();c.clear(color(0xE2E2E2))
    for j,(tag,z,x,y,fs,tx,ty,align) in enumerate(lockups):
        xf(c,d+(w+d)*(j%nx),d+(h+d)*(j//nx),w/1920.)
        rr(c,0.,0.,1920.,1080.,i=W)
        lockup(c,x,y,z)
        txt(c,'Smart animate',tx,ty,fs,0x151519,'Display',-.039,align)
        print(tag,'length',round(width('Smart animate',fs,'Display',-.039)),'icon center',round(x-z*.360375),y)
        c.restore()
    surface.makeImageSnapshot().save(str(S/'edge-identity.png'))
if __name__=='__main__':orientation()

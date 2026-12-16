from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from reply import *
def badge(c,x,y,width):
    im=logo()
    img=sk.Image.fromarray(np.ascontiguousarray(im),colorType=sk.ColorType.kRGB_888x_ColorType) if im.shape[2]==4 else sk.Image.fromarray(np.dstack((im,np.full(im.shape[:2],255,'uint8'))),colorType=sk.ColorType.kRGBA_8888_ColorType)
    h=width*im.shape[0]/im.shape[1]
    g.blit(c,img,x-width/2,y-h/2,width,h)
def large(c,text,x,y,z,w=733,ls=-.014):
    label(c,text,x,y,z,ui.ink,w,ls,.5,opt=144)
def draw(i):
    p,c=ui.page(1920,1080,.375,0xffffff)
    sign=0x202124
    if i==0:
        badge(c,960,295,734)
        large(c,'Mind Maps',1058,614,292)
        ui.icon(c,'map',258,628,237,ui.violet)
    if i==1:
        badge(c,960,347,1067)
        g.rr(c,556.,584.,808.,186.,93.,0xECDCFA)
        ui.icon(c,'map',696,677,109,ui.violet)
        large(c,'Mind Maps',1024,669,117,612)
    if i==2:
        badge(c,960,724,675)
        large(c,'Mind Maps',960,429,326,810)
    if i==3:
        badge(c,960,360,925)
        large(c,'Mind Maps',960,643,279,670)
    if i==4:
        badge(c,960,448,1110)
        ui.icon(c,'map',692,672,102,ui.violet)
        large(c,'Mind Maps',1020,666,117,563)
    if i==5:
        g.rr(c,62,165,1796,750,123,0xF5E9FF)
        large(c,'Mind Maps',1035,466,264,710)
        ui.icon(c,'map',273,476,271,ui.violet)
        g.rr(c,528,653,864,150,76,0xFFFFFF)
        badge(c,960,725,729)
    return ui.result(p)[:,:,:3][:,:,::-1]
if __name__=='__main__':
    all=[draw(k) for k in range(6)]
    result=np.vstack([np.hstack(all[i:i+2]) for i in range(0,len(all),2)])
    cv.imwrite(str(F/'signatures.png'),result)


"""Film plates for Issue No. 1 of the fictional Rift journal."""
from art import *
TX=66
TY=164
TW=1788
TH=720
SPINE=(TX+TW*626/1600)/1920
def furniture(c,i=CHALK,p=TX):
    label(c,'Field journal',p,p-7,37,i)
    label(c,'Issue No. 1',1920*SPINE,p-7,32,i,.5)
    label(c,'Index',1920-p-48,p-7,29,i,1)
    line(c,1920-p-30,p+2,1920-p,p+2,3,i);line(c,1920-p-30,p+15,1920-p,p+15,3,i)
    line(c,p,p+58,1920-p,p+58,2,i)
    line(c,p,920,1920-p,920,2,i)
    label(c,'Water in stone',p,951,59,i,0,'Italic')
    label(c,'Read issue',1920-p-96,965,32,i,1)
    arrow(c,1920-p-33,976,53,i,90)
def front(c,tone=0,detail=1080):
    if tone==0:
        c.clear(color(0xFA360B));ink=0x340604
    elif tone==1:
        crop(c,plate('walls','slate',detail),0,0,1920,1080,z=1.01,cx=.52,cy=.46)
        rr(c,0,0,1920,1080,0,RUST,.088)
        ink=CHALK
    else:
        c.clear(color(0xFAE7C3));ink=0xA10C05
    furniture(c,ink)
    title(c,TX,TY,TW,TH,ink)
def spine(c,detail=1080,band=.247):
    front(c,0)
    x=1920*SPINE
    c.save();box(c,x-band*960,0,1920*band,1080)
    crop(c,plate('walls','slate',detail),x-band*960,0,1920*band,1080,z=1.04,cx=.48,cy=.53)
    furniture(c,CHALK)
    title(c,TX,TY,TW,TH,CHALK)
    c.restore()
def body(c,detail=1080):
    c.clear(color(CREAM))
    title(c,TX,51,139,56,SOOT)
    label(c,'Water in stone',960,61,44,SOOT,.5,'Italic')
    label(c,'01',1920-TX,64,33,SOOT,1)
    line(c,TX,142,1920-TX,142,3,SOOT)
    fit(c,'A river',TX,204,943,334,SOOT,'Italic',-.022)
    fit(c,'wrote this.',TX,621,1692,344,RUST,'Roman',-.004)
    crop(c,plate('light','saffron',detail),1095,196,760,372,1.1,.52,.62)
    line(c,TX,1012,1920-TX,1012,2,SOOT)
def plate_map(k,size):
    detail=2260 if size>=1920 else 1080
    surf,c=sheet(size)
    if k==0:front(c,0)
    if k==1:front(c,1,detail)
    if k==2:spine(c,detail)
    if k==3:body(c,detail)
    if k==4:
        c.clear(color(0))
        title(c,TX,TY,TW,TH,W)
        furniture(c,W)
    if k==5:
        c.clear(color(0))
        fit(c,'wrote',54,85,1347,401,0xFF0000,'Roman',-.005)
        fit(c,'this.',634,537,1207,471,0x00FF00,'Italic',-.03)
    if k==6:
        c.clear(color(0))
        crop(c,plate('light','saffron',detail),0,0,1920,1080,z=1.,cx=.45,cy=.67)
    return pixels(surf)
if __name__=='__main__':
    tiles=[plate_map(i,640) for i in [2,1,3,5]]
    encode(S/'journal.jpg',np.vstack([np.hstack(tiles[k:k+2]) for k in (0,2)]))

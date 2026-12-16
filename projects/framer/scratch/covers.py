"""Six candidate registrations of the field journal."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from art import *
def top(c,i=CHALK,p=65):
    label(c,'Field journal',p,p-5,36,i)
    label(c,'01',943,p-2,28,i,.5)
    label(c,'Index',1920-p-48,p-2,28,i,1)
    line(c,1920-p-30,p+6,1920-p,p+6,3,i);line(c,1920-p-30,p+18,1920-p,p+18,3,i)
    line(c,p,p+62,1920-p,p+62,2,i)
def lower(c,i=CHALK,p=66):
    line(c,p,920,1920-p,920,2,i)
    label(c,'Water in stone',p,951,59,i,0,'Italic')
    label(c,'Read issue',1920-p-96,965,32,i,1)
    arrow(c,1920-p-37,978,48,i,90)
def cover(c,k):
    w=plate('walls','slate',700);l=plate('light','saffron',700)
    c.clear(color(CREAM))
    if k==0:
        crop(c,w,0,0,1920,1080,z=1.04,cx=.53,cy=.46)
        rr(c,0,0,1920,1080,0,RUST,.15)
        top(c);lower(c)
        title(c,66,167,1788,715)
    elif k==1:
        c.clear(color(VERMILION))
        title(c,65,161,1790,731,SOOT)
        crop(c,w,890,15,534,1050,1.1,.5,.5)
        c.save();box(c,890,15,534,1050)
        title(c,65,161,1790,731,CREAM)
        c.restore()
        top(c,SOOT);lower(c,SOOT)
    elif k==2:
        c.clear(color(0xFAEBC7))
        top(c,SOOT)
        lower(c,SOOT)
        crop(c,w,612,0,736,1080,1.02,.52,.65)
        title(c,65,165,1790,713,RUST)
        c.save();box(c,612,0,736,1080)
        title(c,65,165,1790,713,CREAM)
        c.restore()
    elif k==3:
        c.clear(color(VERMILION))
        top(c,SOOT);lower(c,SOOT)
        title(c,60,158,1800,730,SOOT)
        c.save();box(c,0,0,1920,1080)
        p=sk.Path()
        for q in mast():p.addPath(q)
        p.setFillType(sk.PathFillType.kEvenOdd)
        f=fit(None,p,60,158,1800,730)
        c.clipPath(f,doAntiAlias=True)
        crop(c,l,0,0,1920,1080,z=1.1,cx=.47,cy=.52)
        c.restore()
    elif k==4:
        c.clear(color(VINE))
        crop(c,w,0,0,1920,1080,z=1.01,cx=.5,cy=.46)
        rr(c,0,0,1920,1080,0,SOOT,.24)
        top(c)
        lower(c)
        fit(c,'RIFT',62,166,1796,716,CHALK,k='Roman',ls=-.029)
    elif k==5:
        c.clear(color(0xFC4614))
        top(c,SOOT);lower(c,SOOT)
        title(c,64,154,1792,721,0x390708)
        crop(c,w,530,0,475,1080,1.08,.54,.5)
        c.save();box(c,530,0,475,1080)
        title(c,64,154,1792,721,CREAM)
        c.restore()
if __name__=='__main__':
    items=[]
    for i in range(6):
        guard.budget(PROJECT)
        surf,c=sheet(640)
        cover(c,i)
        img=pixels(surf)
        items.append(img)
    row=np.full((3*368,2*648,3),17,np.uint8)
    for k,item in enumerate(items):
        x=k%2*648;y=k//2*368
        row[y:y+360,x:x+640]=item
    encode(S/'covers.jpg',row)

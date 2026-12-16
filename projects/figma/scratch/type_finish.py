"""Optical spacing check at native presentation and thumbnail widths."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
cv.setNumThreads(1)
def title(c,x,y,tracking,rt=0.,face='Display',size=211.):
    if not rt:return txt(c,'Smart animate',x,y,size,0x16161A,face,tracking)
    span=width('Smart animate',size,face,tracking)+rt
    suffix='t animate'
    txt(c,'Smar',x-span*.5,y,size,0x16161A,face,tracking,0.)
    txt(c,suffix,x+span*.5-width(suffix,size,face,tracking),y,size,0x16161A,face,tracking,0.)

settings=[(-.039,0),(-.029,0),(-.035,4),(-.035,7)]
sheet=np.full((4*245-5,1450,3),236,np.uint8)
results=[]
for j,(tracking,rt) in enumerate(settings):
    guard.budget(ROOT)
    q=sk.Surface(1920,230)
    c=q.getCanvas();c.clear(color(W))
    title(c,960.,116.,tracking,rt)
    im=np.asarray(q.makeImageSnapshot())[:,:,:3].copy()
    y=245*j
    sheet[y+5:y+235,:277]=im[:,650:927]
    sheet[y+5:y+235,283:540]=im[:,1345:1602]
    h=101
    sheet[y+70:y+70+h,562:1402]=cv.resize(im,(840,h),interpolation=cv.INTER_AREA)
    q=sk.Surface(384,216)
    c=q.getCanvas();c.clear(color(W));c.scale(.2,.2)
    title(c,960.,378.,tracking,rt)
    lockup(c,960.,783.,601.)
    m=np.asarray(q.makeImageSnapshot())[:,:,:3].copy()
    sheet[y+177:y+235,790:1174]=m[48:106]
    info={'tracking':tracking,'rt':rt,'width':round(width('Smart animate',211.,'Display',tracking)+rt,2)}
    for w in [1920,1280,960,640,384]:
        reduced=cv.resize(im,(w,round(230*w/1920)),interpolation=cv.INTER_AREA)
        counts=[]
        for level in (90,128,165):
            count,_,_,_=cv.connectedComponentsWithStats((reduced[:,:,1]<level).astype('uint8'),8)
            counts.append(count-1)
        info[w]=counts
    results.append(info)
    print(info)
cv.imwrite(str(S/'kerning-projections.png'),sheet)
(S/'kerning-projections.json').write_text(json.dumps(results,indent=2),encoding='utf-8')

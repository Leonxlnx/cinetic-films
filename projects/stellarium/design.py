"""Type masters in the 1920 × 1080 camera gate. Each raster originates from a shaped outline."""
from inputs import *
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
import ink as g
import skia as sk
from functools import lru_cache
from math import *
old_face=g.face
@lru_cache(None)
def instance(weight=500,opsz=40):
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    fn=C/f'dm-{weight}-{opsz}.ttf'
    if not fn.exists():
        base=TTFont(A/'DMSans[opsz,wght].ttf',recalcTimestamp=False)
        obj=instantiateVariableFont(base,{'wght':weight,'opsz':opsz},inplace=True)
        obj.recalcTimestamp=False
        obj.save(fn)
    return fn
@lru_cache(None)
def face(k):
    if k=='Roman':p=A/'InstrumentSerif-Regular.ttf'
    elif k=='Italic':p=A/'InstrumentSerif-Italic.ttf'
    elif k.startswith('DM'):p=instance(int(k[2:]))
    else:return old_face(k)
    t=sk.Typeface.MakeFromFile(str(p))
    m=t.getUnitsPerEm()
    return g.hb.Font(g.hb.Face(p.read_bytes())),sk.Font(t,m),m
g.face=face
def paper(w=1920,h=1080,z=1):
    surface=sk.Surface(round(w*z),round(h*z))
    canvas=surface.getCanvas()
    canvas.clear(0);canvas.scale(z,z)
    return surface,canvas
def rgba(s):
    return s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
def glyph(c,q,x,y,z,anchor=(.5,.5),color=g.W):
    bounds=q.getBounds()
    w=bounds.width()*z
    h=bounds.height()*z
    left=x-anchor[0]*w
    top=y-anchor[1]*h
    g.xf(c,left-bounds.left()*z,top-bounds.top()*z,z)
    c.drawPath(q,g.paint(color))
    c.restore()
    return np.array([left,top,w,h])
def label(c,text,x,y,w,font='DM500',ls=-.03,anchor=(.5,.5)):
    q,advance,m=g.shape(text,font,ls)
    return glyph(c,q,x,y,w/q.getBounds().width(),anchor)
def styled(name,weight=475,w=1530.,gap=.12,serif=False):
    font='Roman' if serif else 'DM'+str(weight)
    letters=[g.shape(ch,font,0.)[0] for ch in name]
    H=g.shape('H',font,0.)[0].getBounds().height()
    widths=np.array([p.getBounds().width()/H for p in letters])
    for j,ch in enumerate(name):
        if ch=='O':widths[j]=1.
    gaps=np.full(len(name)-1,gap)
    if name[-1]=='.':gaps[-1]*=.83
    if name=='GONE.' and not serif and weight<480:
        gaps=np.array([.066,.084,.093,.092]) if weight>396 else np.array([.018,.027,.071,.074])
    unit=w/(sum(widths)+sum(gaps))
    s,c=paper(z=1.5)
    x=960.-w*.5
    rects=[]
    solar=None
    for j,(ch,path,r) in enumerate(zip(name,letters,widths)):
        a=unit*r
        if ch=='O':
            box=[x,540.-unit*.5,a,unit]
            solar=(x+a*.5,540.,unit*.5)
        elif ch=='.':
            box=glyph(c,path,x,540.+unit*.5,unit/H,(0.,1.))
        else:
            box=glyph(c,path,x,540.,unit/H,(0.,.5))
        rects.append([float(v) for v in box])
        x+=a
        if j<len(gaps):x+=unit*gaps[j]
    return rgba(s)[:,:,3].copy(),dict(sun=solar,rects=rects,weight=weight,width=w,font=font)
def plate(text,width,font,spacing=-.035,z=1.5):
    s,c=paper(z=z)
    bounds=label(c,text,960.,540.,width,font,spacing)
    return rgba(s)[:,:,3].copy(),bounds
def sdf(alpha):
    mask=(alpha>127).astype('uint8')
    inside=cv.distanceTransform(mask,cv.DIST_L2,5)
    outside=cv.distanceTransform(1-mask,cv.DIST_L2,5)
    d=np.where(mask>0,inside-.5,.5-outside).astype('float32')
    d=cv.GaussianBlur(d,(5,5),.94)
    return np.uint8(np.clip(128.+3.7*d,0.,255.))
def resources(key='v1',weight=485,serif=False):
    file=C/f'letters-{key}.npz'
    if not file.exists():
        alpha,geo=styled('GONE.',weight,1550.,.118,serif)
        wall,b=plate('GOING.',1480.,'DM765',-.042)
        italic,j=plate('Going.',1250.,'Italic',-.031)
        geo['wall']=b.tolist();geo['italic']=j.tolist()
        print('Type',geo)
        np.savez(file,final=np.stack([alpha,sdf(alpha)],axis=-1),first=wall,
                 second=np.stack([italic,sdf(italic)],axis=-1),geo=json.dumps(geo))
    return np.load(file)
if __name__=='__main__':resources()


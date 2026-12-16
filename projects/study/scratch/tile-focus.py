"""Projected area sign at the lip of a turning unit."""
from pathlib import Path
import inspect,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from squares import *
import squares,film
code=inspect.getsource(squares.tile)
code=code.replace('if b>.0001:','if b*(F+bias)>.5*u:').replace('if face>.0007:','if face*(F+bias)>h:')
exec(code,globals())
def picture(fn,d,k,i,j,side):
    stage=sk.Surface(side,side)
    c=stage.getCanvas()
    c.clear(color(WHITE))
    scale=side/PITCH_U
    c.scale(scale,scale)
    c.translate(-i*PITCH_U,-j*PITCH_U)
    fn(c,k,i,j,d,factor_ink(k),number_ink(k))
    return pixels(stage)
def contact():
    table=[.014,.033,.036,.492,.4986,.49946,.50043,.50149]
    s=728;w=220;h=136
    doc=np.full(((h+1)*len(table)+1,4*(w+1)+1,3),64,np.uint8)
    for i,d in enumerate(table):
        guard.budget(PROJECT)
        values=[picture(fn,d,0,1,1,s) for fn in (squares.tile,tile)]
        delta=cv.absdiff(*values)
        x=int(np.argmax(cv.cvtColor(delta,cv.COLOR_RGB2GRAY).sum(axis=0)))
        if not delta.max():x=s//2
        x=max(0,min(s-w,x-w//2))
        y=(s-h)//2
        print(d,x,delta.max(),round(delta.mean(),3))
        for k,rgb in enumerate([*values,cv.convertScaleAbs(delta,alpha=3.)]):
            a=i*(h+1)+1;b=k*(w+1)+1
            doc[a:a+h,b:b+w]=rgb[y:y+h,x:x+w]
        b=3*(w+1)+1
        doc[a:a+h,b:b+h]=cv.resize(values[-1],(h,h),interpolation=cv.INTER_AREA)
    encode(S/'tile-focus.png',doc)
if __name__=='__main__':contact()

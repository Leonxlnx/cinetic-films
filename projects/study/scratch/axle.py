"""Continuous dark side walls at the tiny corner of a reversing numeral."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import measure as m
from measure import *
import inspect
def variants():
    original=m.reverse_two
    source=inspect.getsource(original)
    yield original
    for slices in [18,31]:
        d={}
        script=source.replace('range(6):','range('+str(slices)+'):').replace('j/6.','j/'+str(slices)+'.')
        exec(script,vars(m),d)
        yield d['reverse_two']
def close(frame,x,y,w,h,version,n):
    t=frame/FPS
    values=[]
    prior=m.reverse_two
    try:
        m.reverse_two=version
        for j in range(n):
            instant=t+((j+.5)/n-.5)*EXPOSURE/FPS
            s=sk.Surface(w,h);c=s.getCanvas()
            c.clear(color(WHITE))
            c.translate(960.-x+.5*w,540.-y+.5*h)
            m.factor(c,instant-ASSEMBLY)
            values.append((pixels(s).astype(np.float32)/255.)**1.67)
    finally:m.reverse_two=prior
    return np.round(255.*np.mean(values,axis=0)**(1./1.67)).astype(np.uint8)
def render():
    drawings=[]
    for f,x,y in [(1873,797,606),(1871,712,538),(1875,741,534),(1879,713,452)]:
        row=[]
        guard.budget(PROJECT)
        for q in variants():
            tile=close(f,x,y,163,79,q,13)
            item=cv.resize(tile,None,fx=2.65,fy=2.65,interpolation=cv.INTER_NEAREST)
            row.append(item)
        drawings.append(np.hstack(row))
    encode(S/'axle-junction.png',np.vstack(drawings))
if __name__=='__main__':render()

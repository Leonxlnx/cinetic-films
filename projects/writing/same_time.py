"""Hold the camera still while the same type crosses a render boundary."""
from movie import *
from receipt import save
import pick
from PIL import Image,ImageDraw

def measure():
    w=864
    stage=Film(w,2)
    h=stage.h
    result=[]
    grid=Image.new('RGB',(3*352,10*(198+19)),(33,34,41))
    pen=ImageDraw.Draw(grid)
    def plate(func):
        budget(ROOT)
        payload=func().read(components=3,alignment=1)
        return np.frombuffer(payload,np.uint8).reshape((h,w,3)).copy()
    def compare(f,name,left,right):
        x=plate(left)
        y=plate(right)
        error=np.abs(x.astype('i2')-y)
        intensity=error.max(axis=2)
        rgb=np.clip(error*3,0,255).astype('u1')
        j=len(result)
        for i,(arr,label)in enumerate([(x,'Outgoing'),(y,'Incoming'),(rgb,'Absolute difference x3')]):
            px,py=i*352,j*217
            grid.paste(Image.fromarray(arr).resize((352,198),Image.Resampling.LANCZOS),(px,py))
            pen.text((px+6,py+198),f'{f:.3f}   {name}   {label}',fill='white')
        values=dict(frame=f,passage=name,pixel_change_over_32=int(np.sum(intensity>32)),
                    fraction=float(np.mean(intensity>32)),mae=float(error.mean()),maximum=int(intensity.max()))
        print(name,round(values['mae'],4),values['maximum'],values['pixel_change_over_32'],flush=True)
        result.append(values)
    compare(100.,'Ellipsis',lambda:stage.begin(100./60.,2),lambda:stage.entry(100./60.+.00001))
    compare(319.,'Forth',lambda:stage.kinetic(PULL),lambda:stage.entry(PULL))
    compare(932.,'Three bars',lambda:stage.app(932./60.-.00002),lambda:stage.app(932./60.))
    compare(1035.,'Seven lines',lambda:stage.app(17.25),lambda:Pick.frame(stage,.0))
    def choose(i,t):
        old=pick.viewtime
        def swapped(ignored):
            s=old(t)
            assert s['force']==0.
            delta=(pick.layout(i)-pick.layout(s['k']))*[s['em'],1.36*s['em']]
            s['view']['move']+=s['view']['spin']@np.array([*delta,0.])
            s['k']=i
            s['u0']=t-POINTS[i]
            return s
        pick.viewtime=swapped
        try:return Pick.frame(stage,t)
        finally:pick.viewtime=old
    for i,local in enumerate((3.19,5.3555)):
        compare(1035.+local*60.,'Wave '+str(i+1),lambda:choose(i,local),lambda:choose(i+1,local))
    compare(1575.,'Collect',lambda:Pick.frame(stage,9.),lambda:stage.resolve(.0))
    compare(1830.,'List',lambda:stage.resolve(4.25),lambda:stage.results(30.5))
    compare(2031.,'Return',lambda:stage.results(33.85-.00002),lambda:stage.results(33.85))
    compare(2115.,'Three dots',lambda:stage.results(35.25),lambda:stage.sign(35.25,2))
    grid.save(V/'same-time.png')
    save(V/'same-time.json',dict(width=w,height=h,method='Before and after representations at the same instant, no shutter. The opening, bars and return use a subframe epsilon. The two waves preserve projected position when shifting the local origin.',samples=result))
if __name__=='__main__':measure()


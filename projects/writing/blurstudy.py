"""Compare shutter densities inside a small part of a native 1920 × 1080 sensor."""
from movie import *
from PIL import Image,ImageDraw
from receipt import save
import movie

def exposures(frame,n):
    return [max(.0,(frame+(i+.5-.5*n)/n*160./360.)/60.)for i in range(n)]

class Detail(Film):
    fp32=False
    def buffer(self,key,dtype='f2',size=None):
        return super().buffer(key,'f4' if key=='sum' and self.fp32 else dtype,size)
    def __init__(self,width=352):
        super().__init__(width,2)
        self.crop=self.sz
    def draw(self,k,dst,textures=(),n=3,**fields):
        if dst is self.ms:self.sz=(1920,1080)
        try:return super().draw(k,dst,textures,n,**fields)
        finally:self.sz=self.crop
    def zone(self,x,y):
        w,h=self.crop
        x=min(1920-w,max(0,int(x)-w//2))
        y=min(1080-h,max(0,int(y)-h//2))
        # OpenGL projects to the full sensor here. Only the small portion of
        # that viewport covering the framebuffer is rasterized.
        self.ms.viewport=(-x,-y,1920,1080)
        return x,y,w,h

DEFAULT={
    346:(520,472,23),
    575:(211,541,11),
    653:(1371,728,19),
    916:(1564,540,41),
    918:(1500,540,44),
    1878:(401,330,16),
    166:(1508,540,34),
    202:(952,540,34),
    258:(448,540,36),
    1231:(893,621,29),
    1350:(894,578,22),
    1608:(873,201,23),
    1695:(1350,364,27),
    2045:(843,490,20),
}
def stats(a,b):
    v=np.int16(a)-np.int16(b)
    e=np.sqrt(np.mean(v.astype('f4')**2,axis=2))
    return dict(rmse=float(np.sqrt((e**2).mean())),p99=float(np.percentile(e,99.)),peak=float(e.max()))
def inspect(o):
    assert len(o.frames)<=6 and o.width<=512 and o.width%16==0
    scene=Detail(o.width)
    scene.fp32=o.fp32
    w,h=scene.crop
    count=3 if not o.fast else 2
    grid=Image.new('RGB',(count*w,(h+20)*len(o.frames)),(27,30,39))
    pen=ImageDraw.Draw(grid)
    summary={}
    for i,f in enumerate(o.frames):
        budget(ROOT)
        x,y,m=DEFAULT[f]
        loc=scene.zone(x,y)
        levels=[movie.samples(f/60.),m]
        if not o.fast:levels.append(max(58,2*m))
        crops=[]
        for j,n in enumerate(levels):
            rgb=scene.expose(exposures(f,n))
            pic=Image.frombytes('RGB',scene.crop,rgb)
            origin=(j*w,i*(h+20))
            grid.paste(pic,origin)
            pen.text((origin[0]+5,origin[1]+h+1),f'{f}   {n} exposures',fill=(245,245,245))
            crops.append(np.array(pic))
        result=dict(view=loc,samples=levels,deltas=[stats(c,crops[-1])for c in crops[:-1]])
        summary[str(f)]=result
        print(f,levels,[(round(q['rmse'],3),round(q['p99'],1))for q in result['deltas']],flush=True)
    save(V/(o.key+'.json'),summary)
    grid.save(V/(o.key+'.png'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=352)
    p.add_argument('--key',default='blur1')
    p.add_argument('--frames',type=int,nargs='+',default=[346,575,653,916,918,1878])
    p.add_argument('--fast',action='store_true')
    p.add_argument('--float',dest='fp32',action='store_true')
    inspect(p.parse_args())


"""Follow the receding stop through one line, holding the word and end positions fixed."""
from movie import *
from PIL import Image,ImageDraw

class Departure(Film):
    def art(self,key,origin,size,*args,**kw):
        if key=='signature-to':
            amount,anchor=kw['sweep']
            rise,fulcrum=kw['shade']
            if self.take==0:fulcrum=.27
            if self.take==1:fulcrum=.709
            if self.take==2:fulcrum=mix(.715,.442,ramp(amount,.21,.76))
            if self.take==3:fulcrum=.604
            kw['shade']=(rise,fulcrum)
        return super().art(key,origin,size,*args,**kw)
def compare(o):
    scene=Departure(o.width,2)
    w,h=scene.sz
    a,b=round(h*.105),round(h*.557)
    grid=Image.new('RGB',(w*len(o.take),(b-a+18)*len(o.frames)),(27,30,39))
    pen=ImageDraw.Draw(grid)
    for i,f in enumerate(o.frames):
        for j,k in enumerate(o.take):
            scene.take=k
            data=scene.expose(shutter(f,.41))
            frame=Image.frombytes('RGB',scene.sz,data)
            xy=(j*w,i*(b-a+18))
            grid.paste(frame.crop((0,a,w,b)),xy)
            pen.text((xy[0]+5,xy[1]+b-a+1),f'{f}   {k}',fill=(245,245,245))
    grid.save(V/(o.key+'.png'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=368)
    p.add_argument('--take',type=int,nargs='+',default=[0,1,2])
    p.add_argument('--frames',type=int,nargs='+',default=[2164,2169,2172,2175,2178,2181,2184])
    p.add_argument('--key',default='readout')
    compare(p.parse_args())


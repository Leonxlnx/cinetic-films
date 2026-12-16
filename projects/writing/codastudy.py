"""Motion comparison for the three surviving points."""
from movie import *
from PIL import Image,ImageDraw

def echo(pos,r,glow,identity,col,t,take):
    i=round((identity-.09)/.4)
    if i<0 or i>2 or t<40.18 or not take:return pos,r,glow,col
    contact=[40.5,41.25,42.][i]
    # The two low notes and the pen catch repeat three beats at quarter speed.
    u=ramp(t,contact-.302,contact)
    bounce=max(.0,sin(pi*u))**1.05
    after=sin(pi*ramp(t,contact-.009,contact+.144))
    if take==1:
        pos=pos+np.array([.0,-(36.-7.*i)*bounce+2.6*after])
        r*=1.+.139*bounce+.025*after
        glow+=bounce*.79
    elif take==2:
        pos=pos+np.array([.0,-(15.-2.*i)*bounce+1.6*after])
        r*=1.+.212*bounce+.08*after
        glow+=bounce*.88
    elif take>=3:
        pos=pos+np.array([.0,-(21.-4.*i)*bounce+2.1*after])
        r*=1.+.19*bounce+.061*after
        col=g.tint(col,[0x5577ef,0xb35cec,0xf74390][i],bounce**.7)
    return pos,r,glow,col

class Echo(Film):
    tap_ending=False
    def stamp(self,pos,r,glow=0.,identity=.5,col=INK,opacity=1.,view=None):
        pos,r,glow,col=echo(pos,r,glow,identity,col,self.t,self.take)
        super().stamp(pos,r,glow,identity,col,opacity,view)

def compare(o):
    scene=Echo(o.width,2)
    h=o.width*9//16
    grid=Image.new('RGB',(o.width*len(o.take),(h+16)*len(o.frames)),(27,30,39))
    pen=ImageDraw.Draw(grid)
    for r,f in enumerate(o.frames):
        for j,k in enumerate(o.take):
            budget(ROOT)
            scene.take=k
            data=scene.expose(shutter(f,.36))
            xy=(j*o.width,r*(h+16))
            grid.paste(Image.frombytes('RGB',scene.sz,data),xy)
            pen.text((xy[0]+5,xy[1]+h+1),f'{f}    Take {k}',fill=(240,240,240))
    out=V/(o.key+'.png')
    grid.save(out)
    print(out)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=448)
    p.add_argument('--key',default='echo')
    p.add_argument('--frames',type=int,nargs='+',default=[2414,2421,2428,2466,2511,2520])
    p.add_argument('--take',type=int,nargs='+',default=[1,2,3])
    compare(p.parse_args())


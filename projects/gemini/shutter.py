"""Inspect the two quick dissolves at native scale and compare a deeper shutter.
All probes use the project's source coordinates and original glyph atlas."""
from sequence import *
from reels import taps
import argparse
CROPS={
    21: (667,270), 45:(383,118), 71:(1221,346),
    160:(1248,358),170:(589,122),173:(374,211),175:(226,193),
    177:(785,183),178:(899,120),179:(867,603),181:(358,683),
    197:(1269,935),201:(1386,620),206:(1169,426),209:(697,345),
    342:(235,885),353:(347,763),357:(1100,623),361:(251,420),
    367:(540,171),372:(484,476),377:(435,217),398:(1489,366)
}
def view(p,left,top,width,height):
    return p.replace('in vec2 st;',f'''in vec2 st;
vec2 localSt=st;
vec2 frameSt=(vec2({float(left)},{float(top)})+st*vec2({float(width)},{float(height)}))/FRAME;''').replace('vec2 p=(st-.5-jitter)*FRAME;', 'vec2 p=(frameSt-.5-jitter)*FRAME;').replace('vec2 uv=st-jitter;', 'vec2 uv=frameSt-jitter;')
class Microscope(Stage):
    custom={}
    def camera(self):
        return dict(clock=self.clock,jitter=(self.jitter[0]*self.w/1920.,self.jitter[1]*self.h/1080.),
                    outputSize=(1920,1080),temporal=self.temporal,leftTop=self.pos)
    def program(self,filename,vert=SCREEN):
        if filename not in ('concert.glsl','joint.glsl'):return super().program(filename,vert)
        src=view(self.custom.get(filename,glsource(filename)),0,0,self.w,self.h)
        src=src.replace('vec2 localSt=st;', 'uniform vec2 leftTop;').replace('vec2(0.0,0.0)+st*vec2','leftTop+st*vec2')
        return self.ctx.program(vertex_shader=vert,fragment_shader='#version 430\n#define FINE\n'+LIB+src)
    def retarget(self,custom):
        for file in ('concert.glsl','joint.glsl'):
            if file in self.fullscreens:
                p,q=self.fullscreens.pop(file)
                q.release();p.release()
        self.custom=custom
    def see(self,index,exposures):
        self.pos=CROPS[index]
        self.frame();self.temporal=.421/(exposures*FPS)
        jitter=pattern(8) if exposures>8 else pattern(exposures)
        for j in range(exposures):
            delta=((j+.5)/exposures-.5)*.421
            acts.programme(self,max(0.,(index+delta)/FPS),jitter[j%len(jitter)])
            self.resolve(1./exposures)
        self.grain=.0
        return self.read().copy()
def stats(name,i,x,y):
    err=x.astype('f4')-y
    rms=np.sqrt(np.mean(err*err))
    strong=np.count_nonzero(np.any(np.abs(err)>12.,axis=2))
    peak=np.max(np.abs(err))
    print('%s %3d %.3f %d %.0f'%(name,i,rms,strong,peak),flush=True)
    return np.clip(np.abs(err)*5.,.0,255.).astype('uint8')
def inspect(name,frames,custom,ref=48,width=256,extra=0):
    s=Microscope(width,True)
    base={};control={}
    for i in frames:
        guard.budget(D)
        base[i]=s.see(i,min(8,taps(i)));control[i]=s.see(i,ref)
    s.retarget(custom)
    strips=[]
    for i in frames:
        guard.budget(D)
        a,b=base[i],control[i]
        test=s.see(i,extra or taps(i)) if custom or extra else a
        delta=stats('base',i,a,b)
        cols=[a,b,delta] if not custom and not extra else [a,test,b,delta,stats('test',i,test,b)]
        bar=np.hstack(cols)
        bar[0:1,:,:]=188
        strips.append(bar)
    fn=D/'cache'/f'{name}.png'
    Image.fromarray(np.vstack(strips)).save(fn)
    print(fn)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('frames',nargs='+',type=int)
    p.add_argument('--reference',type=int,default=48)
    p.add_argument('--extra',type=int,default=0)
    p.add_argument('--concert')
    p.add_argument('--joint')
    a0=p.parse_args()
    custom={}
    for f in ('concert','joint'):
        code=getattr(a0,f)
        if code:custom[f+'.glsl']=glsource(code)
    inspect(a0.name,a0.frames,custom,a0.reference,extra=a0.extra)


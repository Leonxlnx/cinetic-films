"""The return. Three optical cuts become the vector identity."""
from stock_study import *
from typework import identity
LOGO_SIZE=104.
LOGO_K=.721
LOGO_GAP=.265
ART_F=2588
def mark_params(size=LOGO_SIZE):
    ix,nx,total,height=identity.layout(960.,540.,size,LOGO_K,LOGO_GAP)
    iy=540.-.065*size
    print('Lockup width',total,'center',960.,540.,'icon',ix,iy,'name',nx,'height',height)
    return ix,iy,nx,size*LOGO_K/identity.iconbox.height()
def subfields(c):
    maps=[]
    for shape in identity.paths:
        sf=surface(1280,768)
        can=sf.getCanvas();can.clear(0);can.translate(640.,384.);can.scale(8.,8.)
        can.translate(-identity.iconbox.centerX(),-identity.iconbox.centerY())
        can.drawPath(shape,fill('#ffffff'))
        maps.append(sdf(sf,8.,factor=8.))
    t=c.texture_array((1280,768,3),1,np.stack(maps).tobytes())
    t.repeat_x=t.repeat_y=False
    return t
def name_map(c):
    k=3.;w=362;h=150
    sf=surface(w*k,h*k);can=sf.getCanvas();can.clear(0);can.scale(k,k)
    identity.name.draw(can,w*.5,h*.5,LOGO_SIZE,'#ffffff')
    return tex(c,pixels(sf)[:,:,3].copy(),mips=True,aniso=1.)

@lru_cache(maxsize=1)
def departure():
    # Project the eye of the last selected negative through the tilted print,
    # then use it as the optical center of the next shot. This is the second
    # time the bird's eye carries a change of scale.
    pose,act=partners(2362.5)
    selected,_=burst(.0)
    x=(selected.xy[0]-960.)*HA/1080.
    y=(540.-selected.xy[1])*HA/1080.+1.15
    point=act.cardOffset+act.cardMat@np.array((x,y,CT*.5))
    return pose.point(point)

def goodbye(t,eye_match=True):
    u=soft(2358.,2439.,t)
    v=lin(2362.5,2467.,t)
    phase=2.14+.617*u+.248*v
    p=force_eye(phase,(1218.-46.*u,715.-148.*u),s=6.31-1.42*u,
                yaw=-19.5+46.66*u,pitch=18.+22.*u,roll=-7.-11.*u,focal=6732.)
    if eye_match and t<2406.:
        original=np.array((1218.,715.))
        q=lin(2362.5,2406.,t)
        drag=(1.-q)**2*(1.+1.79*q)
        drift=(departure()-original)*drag
        drift[1]-=27.*sin(pi*q)**2
        p.xy=tuple(np.asarray(p.xy)+drift)
        p.s-=1.42*drag
    return p,phase

class Seal:
    def __init__(self,c,target,flat,r,b):
        self.c=c;self.src=target;self.flat=flat;self.r=r;self.b=b
        self.vanes=subfields(c)
        self.word=name_map(c)
        self.pass1=Pass(c,(D/'seal.frag').read_text(encoding='ascii'))
        self.lock=mark_params()
        self.alternative=True
        self.eye_match=True
    def sample(self,t):
        if t<2484.:
            pose,phase=goodbye(t,self.eye_match)
            self.b.draw(self.src,pose,phase=phase,mask=True)
            pic=self.src.resolve()
        else:pic=self.r.blank
        self.flat.use()
        pic.use(0);self.vanes.use(1);self.word.use(2)
        self.pass1.draw(flight=0,vanes=1,wordmark=2,frame=min(ART_F,t),lockup=self.lock,variant=float(self.alternative))
        return self.flat.resolve()
    def release(self):
        for x in [self.vanes,self.word,self.pass1]:x.release()

class Film(Stage):
    def __init__(self,width=960,study=True,samples=4):
        super().__init__(width,study,samples)
        self.seal=Seal(self.c,self.src,self.flat,self.r,self.b)
        self.pieces.append(self.seal)
        print(guard.report(D))
    def sample(self,t):
        if t<2362.5:return super().sample(t)
        return self.seal.sample(t)

if __name__=='__main__':
    d=Film(int(sys.argv[1]) if len(sys.argv)>1 else 1120)
    d.paper([2364,2402,2429,2444,2461,2490,2521,2551,2588],name='seal')
    d.release()

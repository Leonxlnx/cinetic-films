"""Twelve moments of one wing stroke on the same angular print."""
from shape import *
from dataclasses import dataclass
from machine import WA,HA

def tip_sample(phase):
    # Numerical duplicate of the flight rig evaluated at a small set of guide
    # joints to find the support hull for print framing, including feather tips.
    edges=np.array([(-42.1,19.),(-45.4,24.8),(-46.35,31.7),(-46.7,38.85),(-47.5,46.0),
          (-48.6,53.35),(-48.,60.1),(-47.3,66.68),(-47.0,73.45),(-46.39,80.58),
          (-45.46,87.44),(-43.64,94.82),(-40.72,101.74),(-36.0,108.63),
          (-29.94,114.02),(-23.81,118.58),(-17.53,121.2),(-10.2,121.88),(-3.2,120.17),(3.4,114.53)])
    x0,z0=edges.T
    z=z0-11.
    h0=2.34+2.1*np.sin(np.clip((z0-10.)/112.,0.,1.)*pi)-.092*(x0+3.)**2/41.
    back=soft(-.40,.82,cos(phase-.22))
    def smooth(a,b,t):
        u=np.clip((t-a)/(b-a),0.,1.)
        return u*u*(3-2*u)
    def joint(a):
        return np.array([0.,sin(a),cos(a)])
    wings=[]
    for side in (-1,1):
        a1=.14+1.05*sin(phase)+.055*side
        a2=.075+1.20*sin(phase-.29)-.32*back
        a3=.08+1.28*sin(phase-.65)-.72*back
        t=np.clip(z/110.,0.,1.)
        sweep=back*.36+.053*sin(phase+.3)
        hand=np.stack((x0-4.,np.maximum(z-27.,0.)),axis=-1)
        flex=hand@rz(sweep)[:2,:2].T
        Z=mix(z,27.+flex[:,1],smooth(18.,36.,z))
        X=x0+flex[:,0]-hand[:,0]
        anchor=vec(X,1.9,11.)
        q=np.clip(Z,0.,26.)
        r=np.clip(Z-26.,0.,23.)
        u=Z-q-r
        middle=mix(a1,a2,smooth(9.,37.,Z))
        pitch=mix(middle,a3,smooth(31.,64.,Z))
        twist=(.033-.18*cos(phase-.32))*smooth(.0,.44,t)
        h=h0-1.9+(X+4.)*twist
        base=anchor+q[:,None]*joint(a1)+r[:,None]*joint(a2)+u[:,None]*joint(a3)
        nn=vec(.0,np.cos(pitch),-np.sin(pitch))
        pos=(base+h[:,None]*nn)*[1.,1.,side]
        wings.append(pos)
    core=np.array([[80.9,4.26,.0],[-71.8,-1.97+3.8*sin(phase-.55),0.],[-3.,-18.7,0.],[26.,20.2,0.],[31.41,7.61,12.16]])
    result=np.concatenate(wings+[core])
    damp=1.-.84*smooth(-15.,34.,result[:,0])
    twist=.033*sin(phase-.22)*damp
    x=result[:,0].copy();y=result[:,1].copy()
    result[:,0]=np.cos(twist)*x-np.sin(twist)*y
    result[:,1]=np.sin(twist)*x+np.cos(twist)*y-1.46*damp*sin(phase)
    return result

def force_eye(ph,xy=(1231.,480.),s=6.9,yaw=-17.,pitch=23.,roll=-9.,focal=6280.):
    return Pose(a=tuple(tip_sample(ph)[-1]),xy=xy,s=s,yaw=yaw,pitch=pitch,roll=roll,focal=focal)

def scan():
    print('View, phase, xlo,xhi,ylo,yhi (far,near,bill,tail,eye)')
    samples=[1.29,1.82,2.38,2.91,3.54,4.18,4.77,5.28,5.79,6.32,6.87,7.43]
    for ph in samples:
        p=force_eye(ph)
        xyz=tip_sample(ph)
        q=p.point(xyz)
        print('%4.2f'%ph,*(f'{np.round(np.r_[w.min(0),w.max(0)]).astype(int).tolist()}' for w in [q[:20],q[20:40],q[40:42]]))
    print('Extrema full downstroke and maximum scale')
    for yaw,pitch,roll in [(-17,23,-9),(-22,11,-8),(-29,27,-16),(-40,31,-16),(-5,17,-4),(-22,34,-8),(12,23,-10)]:
        print(yaw,pitch,roll,end=' ')
        phased=[]
        for ph in np.linspace(1.31,4.32,12):
            q=force_eye(ph,(0,0),6.9,yaw,pitch,roll).point(tip_sample(ph))
            phased.append(q)
        allpts=np.concatenate(phased)
        for pts in [allpts,*phased[::4]]:
            w=pts.max(0)-pts.min(0)
            s=min(1790./w[0],978./w[1])
            print(f'{s*6.9:.2f} {w[0]*s/1920.:.2f}',end=' ')
        print()
def burst(k):
    # The body rises through the stroke. Local adjustment keeps the eye level
    # smooth and the wing envelope inside the same crop in all twelve views.
    ph=2.14+(4.63-2.14)*k/11.
    t=k/11.
    x=1024.+t*238.
    y=711.-388.*soft(.14,.875,t)
    pose=force_eye(ph,(x,y),s=6.04,yaw=-19.5,pitch=18.,roll=-7.,focal=6410.)
    return pose,ph
def supports():
    for k in range(12):
        pp,ph=burst(k);xy=pp.point(tip_sample(ph))
        print(k,round(ph,2),'x',*(round(v) for v in [xy[:,0].min(),xy[:,0].max()]),'y',*(round(v) for v in [xy[:,1].min(),xy[:,1].max()]))

class Contact:
    """A fixed optical negative. A still proof is restricted to three samples."""
    def __init__(self,c,bird,width=1344,study=True):
        w=width;h=round(w*HA/WA)
        poses=[0,5.5,11] if study else list(range(12))
        self.c=c;self.count=len(poses)
        self.pics=c.texture_array((w,h,len(poses)),4)
        self.pics.repeat_x=self.pics.repeat_y=False
        out=Target(c,w,h,samples=4)
        for i,k in enumerate(poses):
            pp,ph=burst(k)
            bird.draw(out,pp,phase=ph,bg=.14)
            self.pics.write(out.resolve().read(),viewport=(0,0,i,w,h,1))
        out.release()
        self.pics.build_mipmaps()
        self.pics.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    def release(self):self.pics.release()
    def bind(self,p,unit):
        self.pics.use(unit)
        setval(p,negative=unit,nViews=float(self.count))

if __name__=='__main__':supports()

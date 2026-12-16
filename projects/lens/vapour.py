"""Small 2D incompressible plumes for the restaurant shot.
The source is advected for three steps per output density slice. Camera parallax
comes from sampling the time-evolving field at several depths in food.glsl.
"""
from pathlib import Path
import sys,hashlib,os
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from scipy import fft
W,H=288,224
def cache_name():
    key=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:14]
    return D/'out'/f'steam-{key}.npy'
def curl(q,d):
    return .5*(np.roll(q,-1,axis=d)-np.roll(q,1,axis=d))
def bake(n=150):
    x,y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
    kx=(fft.rfftfreq(W)*2*np.pi).astype('f4')
    ky=(fft.fftfreq(H)*2*np.pi).astype('f4')[:,None]
    denom=(kx*kx+ky*ky)
    denom[0,0]=1.
    mask=np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y))
    mask=np.clip(mask*.051,0.,1.)
    state=np.zeros((H,W,4),dtype='f4')
    warm=234
    frames=[]
    for it in range(-warm,n*3):
        if it%63==0:guard.budget(D)
        t=it/90.
        # Move the density, heat and horizontal/vertical flow together. A calm
        # background updraft carries the hot air into cooler surrounding air.
        X=x-state[:,:,0]-float(.11*np.sin(t*.89))
        Y=y-state[:,:,1]+.782
        state=cv.remap(state,X,Y,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
        state*=np.array([.994,.992,.991,.976],dtype='f4')
        U,V,rho,hot=[state[:,:,i] for i in range(4)]
        # Ignore the air outside the front lip, then break the source into
        # small steam vents. The chopsticks move a little to the right.
        for j,cx0 in enumerate([77.,103.,127.,145.,166.,191.,219.]):
            cx=cx0+7.*np.sin(t*(4.08+.31*j)+j*2.7)+3.*np.sin(t*7.+.77*j)
            cy=182.+11.*np.cos(j*2.31)+3.*np.sin(2.14*t+j)
            cut=np.s_[int(cy)-18:int(cy)+18,int(cx)-28:int(cx)+28]
            dx=x[cut]-cx;dy=y[cut]-cy
            width=5.1+2.9*np.sin(t*3.1+j)**2
            flow=.45+.55*np.sin(3.41*t+2.85*j)**2
            q=np.exp(-((dx/width)**2+(dy/4.7)**2)*.79).astype('f4')*flow
            rho[cut]+=.101*q
            hot[cut]+=.204*q
            U[cut]+=.125*np.sin(4.76*t+j*4.3)*q
            V[cut]-=.038*q
        V-=hot*.064+rho*.0093
        w=curl(V,1)-curl(U,0)
        nx=curl(np.abs(w),1)
        ny=curl(np.abs(w),0)
        force=.118*w/np.sqrt(nx*nx+ny*ny+.000008)
        U+=force*ny;V-=force*nx
        # Pressure projection, with no numerical derivatives at the edges.
        fu=fft.rfft2(U);fv=fft.rfft2(V)
        q=(fu*kx+fv*ky)/denom
        U[:]=fft.irfft2(fu-kx*q)
        V[:]=fft.irfft2(fv-ky*q)
        state*=mask[...,None]
        np.clip(state[:,:,:2],-2.6,2.6,out=state[:,:,:2])
        if it>=0 and it%3==0:
            s=np.maximum(0.,rho+1.23*(rho-cv.GaussianBlur(rho,(0,0),2.3)))
            s*=np.clip((194.-y)/38.,0.,1.)
            frames.append(np.rint(np.clip(s*516.,0,255)).astype('u1'))
    return np.stack(frames)
def texture(s):
    if 'vapour' not in s.bank:
        p=cache_name()
        if not p.exists():
            field=bake()
            tmp=p.with_suffix('.partial.npy')
            np.save(tmp,field)
            os.replace(tmp,p)
        else:field=np.load(p)
        tex=s.ctx.texture3d(field.shape[::-1],1,field.tobytes(),dtype='f1')
        tex.repeat_x=tex.repeat_y=tex.repeat_z=False
        s.bank['vapour']=tex
    return s.bank['vapour']
if __name__=='__main__':
    data=bake()
    np.save(cache_name(),data)
    cv.imwrite(str(D/'cache/steam.png'),np.vstack((np.hstack(data[::24][:3]),np.hstack(data[::24][3:6]))))
    print(cache_name(),data.shape,float(data.mean()),np.percentile(data,99))

"""Variable-speed interpolation on the signed clock shared with the animation.

A fingertip first arrests a running track, sends it backwards, then releases it.
Each output sample has its own source coordinate, velocity and low-pass kernel.
"""
from clocking import *
import numpy as np
import scipy.signal as sg

def smooth_array(x):
    v=np.clip(x,0.,1.)
    return v*v*(3.-2.*v)

def resample(src,points,normal_cut,half=64):
    # A normalized finite sinc with a Blackman-Harris taper, sampled at the
    # actual sub-sample phase. Buffer groups give an upper bound on RAM.
    radius=np.arange(-half+1,half+1,dtype=np.int32)[None,:]
    if np.ndim(normal_cut)==0:normal_cut=np.full(len(points),normal_cut)
    product=np.empty((len(points),2),dtype=np.float32)
    assert np.min(points)>half and np.max(points)+half+2<len(src)
    for i in range(0,len(points),1024):
        pos=points[i:i+1024,None]
        c=np.float64(normal_cut[i:i+1024,None])
        bins=np.floor(pos).astype('i4')+radius
        d=bins-pos
        x=np.cos((pi/half)*d)
        # 0.35875+0.48829*cos(phi)+0.14128*cos(2*phi)+0.01168*cos(3*phi)
        taper=(.35875-.14128)+(.48829-3.*.01168)*x+2.*.14128*x*x+4.*.01168*x*x*x
        ker=c*np.sinc(c*d)*taper
        ker/=np.sum(ker,axis=1,keepdims=True)
        product[i:i+1024]=np.einsum('ij,ijk->ik',ker,src[bins],dtype=np.float64)
    return product

def edge(code,v,u):
    # The bright treatment follows velocity alone. For the close-up treatment
    # the top settles very low at max pressure and opens again at the release.
    travel=smooth_array(u/.218)*smooth_array((1.-u)/.185)
    fast=smooth_array((np.abs(v)-.85)/4.)
    safe=np.minimum(.975,.78/np.maximum(.01,np.abs(v)))
    if code=='direct':
        return safe
    if code=='contact':
        return np.minimum(safe,.976-.834*travel)
    if code=='sweep':
        # Leave some brightness as playback first begins moving backwards.
        return np.minimum(safe,1.-.847*travel*(.86+.14*fast))
    if code=='narrow':
        # More fingertip where the speed crosses zero.
        halt=1.-smooth_array(np.abs(v)/.85)
        return np.minimum(safe,1.-travel*(.814+.065*halt))
    raise KeyError(code)

def in_space(y,progress,style):
    # Follow the same visible drag as the pointer. The record's own stereo field
    # survives. Pan the higher register only and keep the low end centred.
    if style=='direct':return y
    u=progress
    x=smooth_array(u)
    load=smooth_array(u/.27)*smooth_array((1.-u)/.119)
    pan=(.175-.49*x)*load
    mid=np.mean(y,axis=1)
    side=(y[:,0]-y[:,1])*.5
    iir=sg.butter(2,230.,fs=SR,output='sos')
    upper=mid-sg.sosfiltfilt(iir,mid)
    # Panning on a fixed mono bus. One side overtakes the other when moving.
    shift=upper*pan + side*load*(.23 if style!='narrow' else .49)
    q=np.float32(.955*shift)
    return np.stack((y[:,0]-q,y[:,1]+q),axis=1)

def under_finger(src,points,progress,speed,ordinary,style):
    # Place the active window away from the adjacent unaltered music cuts.
    start,end=np.searchsorted(progress,[-.032,1.032])
    u=progress[start:end]
    v=speed[start:end]
    mix=smooth_array((u+.032)/.029)*smooth_array((1.032-u)/.029)
    c=edge(style,v,u)
    y=resample(src,points[start:end],c)
    y=in_space(y,u,style)
    orig=ordinary[start:end]
    ordinary[start:end]+=np.float32((y-orig)*mix[:,None])
    return ordinary

def rejection():
    # A 16 kHz cymbal played at 4.9x would alias near 17.6 kHz with simple
    # interpolation. Verify the anti-alias bound in the steepest turn.
    t=np.arange(66000)/float(SR)
    vel=-4.95
    n=8192
    points=50000.+np.arange(n)*vel+.232
    cut=edge('direct',vel*np.ones(n),np.full(n,.5))
    result={}
    for freq in (695.,2200.,4200.,4850.,6700.,11350.,16000.,19250.):
        x=np.sin(2.*pi*freq*t)
        src=np.stack((x,x),axis=-1).astype('f')
        y=resample(src,points,cut)[:,0]
        loss=10.*np.log10(2.*np.mean(y*y)+1.e-16)
        result[str(freq)]=round(float(loss),2)
    print('gain in dB at -4.95x',result)
    exportjson('test/band-limit.json',result)
    assert min(result[k] for k in ('695.0','2200.0'))>-.1
    assert max(result[k] for k in ('6700.0','11350.0','16000.0','19250.0'))<-84.

if __name__=='__main__':rejection()

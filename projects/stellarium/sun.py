"""Optical centre and apparent lunar radius from the Dallas white-light telescope feed.
The field beyond the recorded corona is a separately modelled streamer treatment.
"""
from design import *
import subprocess as sp
from scipy.ndimage import gaussian_filter1d
R=30000/1001
F0=round(117.52*R)
END=round(131.1*R)
SIDE=688
def native(path,first,last,x0=612,y0=124):
    command=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-ss',str(first/R),'-i',str(path),'-an',
       '-filter_threads','1','-vf',f'crop={SIDE}:{SIDE}:{x0}:{y0},scale=in_color_matrix=bt709:out_range=full:flags=accurate_rnd+full_chroma_int',
       '-pix_fmt','rgb24','-frames:v',str(last-first),'-threads','2','-f','rawvideo','-']
    with sp.Popen(command,stdout=sp.PIPE,cwd=ROOT) as p:
        for i in range(first,last):
            budget(ROOT)
            a=p.stdout.read(SIDE*SIDE*3)
            if len(a)!=SIDE*SIDE*3:raise IOError((path,i))
            yield i,np.frombuffer(a,'uint8').reshape((SIDE,SIDE,3))
        if p.wait()!=0:raise IOError(path)
def disc(im,guess):
    lum=cv.cvtColor(im,cv.COLOR_RGB2GRAY).astype('float32')
    angles=np.linspace(.56,5.48,340)
    x,y=np.cos(angles),np.sin(angles)
    a=np.stack([x,y,np.ones_like(x)],axis=-1)
    target=guess.copy()
    for cutoff,band in ((15.,30.),(5.,12.),(2.,6.)):
        offsets=np.arange(-band,band+.1,.25)
        u=target[0]+x[:,None]*(target[2]+offsets)
        v=target[1]+y[:,None]*(target[2]+offsets)
        samples=cv.remap(lum,u.astype('float32'),v.astype('float32'),cv.INTER_CUBIC)
        delta=samples[:,4:]-samples[:,:-4]
        peak=np.argmax(delta,axis=1)
        err=offsets[peak+2]
        good=(delta.max(axis=1)>18.)&(abs(err)<cutoff)
        if good.sum()<30:return target,0.,0
        target+=np.linalg.lstsq(a[good],err[good],rcond=None)[0]
    return target,float(np.std(err[good])),int(good.sum())
def stack():
    out=C/'dallas.npy'
    if out.exists() and (C/'dallas.json').exists() and json.loads((C/'dallas.json').read_text('utf8'))[0]['frame']==F0:return
    out=C/'dallas.part.npy'
    mmap=np.lib.format.open_memmap(out,dtype='uint8',mode='w+',shape=(END-F0,SIDE,SIDE,3))
    initial=np.asarray([354.,342.,164.])
    records=[]
    for f,im in native(A/'total.mp4',F0,END):
        c,err,n=disc(im,initial)
        c[2]=np.clip(c[2],161.,168.)
        if n>60:initial=c
        else:c=initial
        row=dict(frame=f,seconds=round(f/R,6),disc=c.tolist(),rms=round(err,4),support=n,lights=int(np.count_nonzero(im[:,:,1]>242)))
        records.append(row)
        mmap[f-F0]=im
        if not (f-F0)%12:print(row,flush=True)
    mmap.flush();del mmap
    out.replace(C/'dallas.npy')
    (C/'dallas.json').write_text(json.dumps(records,indent=2),'utf8')
    print('Lunar centre',np.round(np.std([r['disc'] for r in records],axis=0),3))
def field():
    h,w=592,4096
    rng=np.random.default_rng(7441)
    k=np.arange(w,dtype='float32')
    a=k*(2.*np.pi/w)
    r=np.linspace(0.,2.8,h,dtype='float32')[:,None]
    def noise(sigma):
        v=gaussian_filter1d(rng.standard_normal(w).astype('float32'),sigma,mode='wrap')
        return v/(np.std(v)+1.e-6)
    def sample(signal,uv):
        return cv.remap(signal.reshape(1,-1),uv,np.zeros_like(uv),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
    layers=np.zeros((h,w,3),'float32')
    for j in range(8):
        budget(ROOT)
        # Rays spread from an irregular collection of active regions toward
        # broad streamers. Arc length and footpoint spread change with height.
        wind=(1.-np.exp(-2.2*r))*noise(156.)*44.
        plumes=(1.-np.exp(-4.2*r))*noise(66.)*15.
        loops=r*np.exp(-7.*r)*noise(9.)*90.
        phase=k+wind+plumes+loops+3.*r*noise(92.)
        coarse=np.maximum(0.,sample(noise(52.),phase)*.7+1.)**1.4
        fine=np.maximum(0.,sample(noise(7.),phase)+.27)**1.53
        hair=np.maximum(0.,sample(noise(1.43),phase)+.34)**2.1
        g=(.15+.62*coarse)*(.11+.42*fine+.27*hair)
        decay=rng.uniform(.22,.62)
        emission=g*np.exp(-r/decay)
        layers[:,:,j%2]+=emission*.17
    # Magnetic arches above the limb, mostly neutral plasma.
    for j in range(104):
        x=rng.uniform(0,2*pi)
        arc=rng.uniform(.023,.22)
        scale=rng.uniform(.48,1.3)
        idx=np.flatnonzero(abs(np.angle(np.exp(1j*(a-x))))<arc*1.1)
        if not len(idx):continue
        radial=r[:112]*scale
        q=np.angle(np.exp(1j*(a[idx]-x)))
        dist=np.hypot(q,radial)
        thickness=rng.uniform(.0028,.0095)
        strength=np.exp(-((dist-arc)/thickness)**2)*rng.uniform(.19,.62)
        layers[:112,idx,2]+=strength
    packed=np.uint8(np.clip(np.log1p(layers)*144.,0.,255.))
    np.save(C/'streamers.npy',packed)
if __name__=='__main__':
    stack()
    field()


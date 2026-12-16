"""Motion plates for refracted light inside the clock.
The recorded partial phase after totality is used in reverse order here.
Fit both limbs, then index exposures by measured angular separation.
"""
from design import *
import subprocess as sp
from scipy.optimize import least_squares
def circle(p,robust=False):
    a=np.concatenate([p,np.ones((p.shape[0],1))],axis=1)
    b=(p*p).sum(axis=1)
    u,v,w=np.linalg.lstsq(a,b,rcond=None)[0]
    guess=np.array([.5*u,.5*v,sqrt(max(0.,w+.25*(u*u+v*v)))])
    if robust:
        def err(c):return np.hypot(*(p-c[:2]).T)-c[2]
        return least_squares(err,guess,loss='soft_l1',f_scale=.9).x
    return guess
def fit(img):
    red=img[:,:,0]
    mask=np.uint8(red>max(33.,.39*red.max()))
    contours,_=cv.findContours(mask,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)
    big=max(contours,key=cv.contourArea)
    hull=cv.convexHull(big).reshape(-1,2).astype('float64')
    sun=circle(hull,True)
    p=big.reshape(-1,2).astype('float64')
    for _ in range(2):
        rim=np.abs(np.hypot(*(p-sun[:2]).T)-sun[2])<1.6
        sun=circle(p[rim])
    moon=circle(p[~rim],True)
    sep=moon[:2]-sun[:2]
    phase=np.linalg.norm(sep)/sun[2]
    size=moon[2]/sun[2]
    edge=np.abs(np.hypot(*(p-moon[:2]).T)-moon[2])
    error=float(np.mean(edge[~rim]))
    return dict(sun=sun.tolist(),moon=moon.tolist(),separation=float(phase),angle=atan2(sep[1],sep[0]),ratio=float(size),rms=error)
def frame(i):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-ss',str(i),'-i',str(A/'partial.mp4'),
         '-an','-filter_threads','1','-vf','crop=840:720:530:96,scale=out_range=full:in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int',
         '-frames:v','1','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    rgb=sp.check_output(cmd)
    return np.frombuffer(rgb,'uint8').reshape((720,840,3))
def extract():
    items=[]
    for time in np.linspace(49.,157.,32):
        budget(ROOT)
        t=round(float(time*30000/1001))*1001/30000.
        img=frame(t)
        info=fit(img)
        u,v,w=info['sun']
        print('Exposed',round(t,2),round(w,3),round(info['separation'],5),round(info['ratio'],4),round(info['rms'],4),flush=True)
        if not (151.<w<162. and .97<info['ratio']<1.12):
            print('Dropped weak fit',t,flush=True)
            continue
        info['t']=t
        p=np.arange(360,dtype='float32')-179.5
        y,x=np.meshgrid(p,p,indexing='ij')
        z=w/155.
        c=cos(info['angle'])*z;s=sin(info['angle'])*z
        cel=cv.remap(img,u+c*x-s*y,v+s*x+c*y,cv.INTER_CUBIC)
        items.append((info,cel))
    if len(items)<32:raise RuntimeError('Check rejected fits')
    atlas=np.concatenate([np.concatenate([a[1]for a in items[i:i+8]],axis=1) for i in range(0,32,8)],axis=0)
    np.save(C/'phases.npy',atlas)
    lst=[item[0]for item in items]
    (C/'phases.json').write_text(json.dumps(lst,indent=2),'utf8')
    im=cv.resize(atlas,None,fx=.34,fy=.34,interpolation=cv.INTER_AREA)
    cv.imwrite(str(V/'phases.png'),cv.cvtColor(im,cv.COLOR_RGB2BGR))
if __name__=='__main__':extract()

"""Editorial kymographs of three difficult contacts, using the decoded movie.

Rows run forward in native project time. Each horizontal scanline comes
from the actual picture. We follow only the height of the moving subject
so that a hitch in travel or shutter coverage stays visible horizontally.
A separate strip of the soundtrack shows attacks in the same time units.
"""
from pathlib import Path
import math,sys,subprocess,json
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from motion import FPS,LENGTH
from verification import strict,REVIEW
from transport import mechanism
from studio import FULL_BOX,SCALE,FULL,revised_phase,published_window
from registration import CENTER_X

W,H=640,360
R=W/1920
GRAY=(145,151,154)
PAPER=(226,228,228)
INK=(28,25,24)
ROSE=(205,174,250)

def decoded(movie,first,step,lo,hi):
    guard.budget(Z,10)
    assert (lo-first)%step==0 and (hi-lo)%step==0
    frames=(hi-lo)//step
    vf=(f"scale={W}:{H}:in_color_matrix=bt709:in_range=tv:"
        "out_range=pc:flags=area+accurate_rnd+full_chroma_int,format=bgr24")
    cmd=strict(movie,(lo-first)/FPS)+['-an','-map','0:v:0','-vf',vf,'-frames:v',str(frames),
                '-pix_fmt','bgr24','-threads:v','1','-f','rawvideo','pipe:1']
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=2*1024*1024)
    try:
        for i in range(frames):
            if i%60==0:guard.budget(Z,10)
            raw=p.stdout.read(W*H*3)
            if len(raw)!=W*H*3:raise IOError((lo+i*step,len(raw)))
            yield lo+i*step,np.frombuffer(raw,np.uint8).reshape((H,W,3))
        if p.stdout.read(1):raise ValueError('Long scan')
    finally:
        p.stdout.close()
        if p.wait()!=0:raise RuntimeError('Error reading '+movie.name)

def transients(movie):
    """Fast high-frequency RMS and full-band signal. Both are energy, not LUFS."""
    cmd=strict(movie)+['-vn','-map','0:a:0','-ac','2','-ar','48000','-f','f32le','pipe:1']
    data=np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32)
    count=len(data)//1600
    wave=data[:count*1600].reshape(count,800,2)
    def energy(x):return np.sqrt(np.mean(np.square(x),axis=(1,2)))
    return np.stack((energy(wave),energy(np.diff(wave,axis=1))),axis=1)

def sample(im,x,y):
    # Bilinear sampling in a centered pixel grid, with an absolute 3 px
    # thickness. Exposure comes entirely from the decoded movie.
    q=x.astype(np.float32).reshape(1,-1)
    r=y.astype(np.float32).reshape(1,-1)
    return cv.remap(im,q*R-.5,r*R-.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)[0]

def row(im,y):
    return sample(im,(np.arange(W)+.5)/R,np.full(W,y))

def tilted(im):
    # Measure perpendicularly across the diagonal logo stroke, with its
    # center at x=1026, y=540 in the locked final frame.
    para=(np.arange(W)-.5*W+.5)/R
    return sample(im,CENTER_X-para/math.sqrt(2.),540.-para/math.sqrt(2.))

def anchor(f):
    if f<1416:return mechanism(f)[2:4]
    return (FULL_BOX[0]+SCALE*FULL.dot(revised_phase(f)),FULL_BOX[1]+SCALE*FULL.base)

def annotations(view,text,x,y,ink=PAPER,size=.38):
    cv.putText(view,text,(x,y),cv.FONT_HERSHEY_SIMPLEX,size,ink,1,cv.LINE_AA)

def panel(series,label,ticks,energy,first,lo,hi,step,k=3):
    left=56
    right=58 if energy is not None else 10
    extra=39
    result=np.full(((hi-lo)*k+extra+12,left+W+right,3),INK,np.uint8)
    source=np.repeat(np.asarray(series,np.uint8),k*step,axis=0)
    result[extra:extra+len(source),left:left+W]=source
    annotations(result,label,left,24,size=.47)
    for f in ticks:
        i=extra+int((f-lo+.49)*k)
        if i>=extra+len(source):continue
        annotations(result,str(f),9,i+4,GRAY)
        result[i,left-10:left]=ROSE
    if energy is not None:
        local=energy[lo-first:hi-first]
        h,v=np.percentile(energy,99.,axis=0)
        for i,(l,r) in enumerate(local):
            start=extra+k*i
            for n,color,level in ((1,GRAY,l/(h+1e-10)),(2,ROSE,r/(v+1e-10))):
                y=start+n-1
                x=left+W+6
                result[y,x:x+min(right-8,int(43.*level))]=color
    return result

def grip(movie,first,step,energy):
    lo,hi=1268,1452
    raw=[]
    narrow=[]
    stats=[]
    for f,im in decoded(movie,first,step,lo,hi):
        x,y=anchor(f)
        line=row(im,y)
        raw.append(line)
        # Stabilize on the mathematical center, for inspecting the counter
        # and the hand without their large vertical sweep down the frame.
        x1=x+(np.arange(W)-W*.5+.5)*.705
        narrow.append(sample(im,x1,np.full(W,y-4.)))
        if f>1328:
            pin=np.abs(x1-x)<51.
            b,g,r=narrow[-1][pin].astype(np.int16).T
            pink=(r>160)&(r>g+18)&(b>g+7)
            if pink.any():
                span=x1[pin][pink]
                stats.append(dict(frame=f,diameter=round(float(np.ptp(span)),2),
                    center=round(float(.5*(span[0]+span[-1])-x),2)))
    labels=[1270,1287,1299,1306,1316,1325,1337,1348,1358,1365,1386,1408,1416,1431,1448]
    view=panel(raw,'Word  /  rail  /  working grip',labels,energy,first,lo,hi,step)
    held=panel(narrow,'Within 225 px of the grip, centered by design position',labels,None,first,lo,hi,step)
    return view,held,stats

def landing(movie,first,step,energy):
    lo,hi=1816,1932
    field=[]
    fixed=[]
    for f,im in decoded(movie,first,step,lo,hi):
        (u,v,w,h),_=published_window(f)
        field.append(row(im,v+h*.5))
        fixed.append(row(im,540.))
    ticks=[1818,1836,1855,1859,1866,1876,1884,1897,1911,1929]
    return np.hstack((panel(field,'Published thumbnail through its center',ticks,energy,first,lo,hi,step,5),
                      panel(fixed,'Same crossing at y 540',ticks,None,first,lo,hi,step,5)))

def mark(movie,first,step,energy):
    lo,hi=2394,2626
    across=[]
    flat=[]
    for f,im in decoded(movie,first,step,lo,hi):
        across.append(tilted(im))
        flat.append(row(im,540.))
    ticks=[2396,2417,2441,2460,2470,2499,2516,2526,2537,2553,2587,2608]
    return np.hstack((panel(across,'Measured normal through the v0 diagonal',ticks,energy,first,lo,hi,step),
                      panel(flat,'Center row at y 540',ticks,None,first,lo,hi,step)))

def scan(movie,tag,summary):
    first=summary['start']
    last=summary['stop']
    step=FPS//summary['recipe']['rate']
    if first>1268 or last<1452:return
    energy=transients(movie)
    def save(name,im):
        if not cv.imwrite(str(REVIEW/(tag+'-'+name+'.png')),im):raise IOError(name)
    a,b,info=grip(movie,first,step,energy)
    save('grip',np.hstack((a,b)))
    (REVIEW/(tag+'-grip.json')).write_text(json.dumps(info,indent=2))
    if first==0 and last==LENGTH:
        save('landing',landing(movie,first,step,energy))
        save('mark',mark(movie,first,step,energy))

if __name__=='__main__':
    for name in sys.argv[1:]:
        data=json.loads((REVIEW/(name+'-build.json')).read_text(encoding='utf8'))
        path=Z/'final.mp4' if name=='master' else REVIEW/(name+'.mp4')
        scan(path,name,data)

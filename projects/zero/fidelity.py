"""Small optical print comparisons on exactly the encoded frames.

Selected source patches are retained as lossless crops. Nothing is sharpened
or corrected. Decode the H.264 in Rec.709, then measure the same patches
at their original pixel centers. Color and luma are measured separately
because 4:2:0 and grayscale antialiasing can behave very differently.
"""
from pathlib import Path
import math,sys,subprocess,json,hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from motion import FPS

POINTS={
    61:(1274,555), 431:(1230,481), 595:(941,433),
    948:(496,98), 1094:(448,820), 1182:(665,966),
    1299:(524,540),1316:(924,574),1325:(895,651),
    1358:(904,992),1415:(1051,992),1416:(1052,992),
    1710:(1639,882),1796:(1289,366),2038:(961,451),
    2258:(978,508),2353:(952,479),2526:(1026,540),
    2587:(960,540),
}
def points(step):
    return {f+(-f)%step:(x,y) for f,(x,y) in POINTS.items()}

def area(width,f,step):
    x,y=points(step)[f]
    scale=width/1920.
    w=round(scale*292);h=round(scale*146)
    a=max(0,min(width-w,round(x*scale-w/2)))
    b=max(0,min(width*9//16-h,round(y*scale-h/2)))
    return a,b,w,h

def filename(folder,f):
    return folder/f'patch-{f:04d}.png'

def register(folder,f,frame,step):
    if f not in points(step):return
    x,y,w,h=area(frame.shape[1],f,step)
    raw=frame[y:y+h,x:x+w]
    # The binary codec reference is exactly the BGR channels fed into
    # the output transform. Preserve the edge antialiasing in source.
    native=cv.cvtColor(raw,cv.COLOR_BGRA2BGR)
    if not cv.imwrite(str(filename(folder,f)),native):raise IOError(folder)

def luminance(image):
    b,g,r=cv.split(image.astype(np.float32))
    return .0722*b+.7152*g+.2126*r

def contrast(a,b):
    # Low-pass to make limited/full range or matrix errors easier to see.
    y0,y1=luminance(a),luminance(b)
    clean0=cv.GaussianBlur(y0,(9,9),1.6)
    clean1=cv.GaussianBlur(y1,(9,9),1.6)
    residual=clean1-clean0
    a0=float(clean0.mean());a1=float(clean1.mean())
    slope=float(np.mean((clean0-a0)*(clean1-a1)))
    gain=slope/max(1e-8,float(np.var(clean0)))
    offset=a1-gain*a0
    diff=y1-y0
    return dict(
        mean_rgb_error=round(float(cv.absdiff(a,b).mean()),3),
        luma_mae=round(float(np.abs(diff).mean()),3),
        luma_psnr=round(10.*math.log10(65025./max(1e-11,float((diff**2).mean()))),3),
        luma_99_percent=round(float(np.percentile(abs(diff),99.)),3),
        low_frequency_luma_error=round(float(np.abs(residual).mean()),3),
        luma_gain=round(float(gain),4),luma_bias=round(float(offset),3))

def split_view(f,a,b,data):
    h,w=a.shape[:2]
    error=cv.convertScaleAbs(cv.absdiff(a,b),alpha=6.)
    margin=2
    strip=np.full((h+26,w*3+margin*4,3),28,np.uint8)
    for i,img in enumerate((a,b,error)):
        x=margin+i*(w+margin)
        strip[margin:h+margin,x:x+w]=img
    line=f"{f:04d}    original        decoded        absolute error x 6        Y' {data['luma_psnr']:.1f} dB"
    cv.putText(strip,line,(6,h+19),cv.FONT_HERSHEY_SIMPLEX,.407,(213,213,213),1,cv.LINE_AA)
    return strip

def assess(movie,tag,summary):
    from render import BUILD
    from verification import strict,REVIEW
    source=BUILD/(summary['profile']+'-'+summary['source'])
    recipe=summary['recipe'];step=FPS//recipe['rate']
    first,last=summary['start'],summary['stop']
    width=recipe['width'];height=width*9//16
    guard.budget(P,10)
    take=sorted(f for f in points(step) if first<=f<last and filename(source,f).exists())
    if not take:return []
    indexes=[(f-first)//step for f in take]
    keep='+'.join(f'eq(n,{i})' for i in indexes)
    transform=(f"select='{keep}',scale=iw:ih:in_color_matrix=bt709:in_range=tv:"
        "out_range=pc:flags=bicubic+accurate_rnd+full_chroma_int,format=bgr24")
    cmd=strict(movie)+['-an','-map','0:v:0','-vf',transform,'-fps_mode','passthrough',
                         '-pix_fmt','bgr24','-threads:v','1','-f','rawvideo','pipe:1']
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=2*1024*1024)
    numbers=[]
    views=[]
    try:
        for i,k in enumerate(take):
            if i%5==0:guard.budget(P,10)
            raw=proc.stdout.read(width*height*3)
            if len(raw)!=width*height*3:raise IOError('Short pixel probe')
            img=np.frombuffer(raw,np.uint8).reshape((height,width,3))
            x,y,w,h=area(width,k,step)
            sample=img[y:y+h,x:x+w]
            reference=cv.imread(str(filename(source,k)))
            if sample.shape!=reference.shape:raise ValueError((sample.shape,reference.shape))
            data=contrast(reference,sample)
            numbers.append(dict(frame=k,box=[x,y,w,h],decoded_bgr24_sha256=hashlib.sha256(raw).hexdigest(),**data))
            views.append(split_view(k,reference,sample,data))
        if proc.stdout.read(1):raise ValueError('Long pixel probe')
    finally:
        proc.stdout.close()
        if proc.wait()!=0:raise RuntimeError('Pixel comparison decoder')
    for i in range(0,len(views),8):
        if not cv.imwrite(str(REVIEW/f'{tag}-patches-{i//8+1}.png'),np.vstack(views[i:i+8])):
            raise IOError('Cannot save patch sheet')
    (REVIEW/f'{tag}-patches.json').write_text(json.dumps(numbers,indent=2))
    peak=max(numbers,key=lambda z:z['low_frequency_luma_error'])
    print("Largest low-frequency luma difference",peak,flush=True)
    return numbers

if __name__=='__main__':
    for name in sys.argv[1:]:
        data=json.loads((P/'review'/(name+'-build.json')).read_text(encoding='utf8'))
        movie=P/'final.mp4' if name=='master' else P/'review'/(name+'.mp4')
        assess(movie,name,data)

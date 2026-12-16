"""Decode both sides of each join and compare the real images to source.
The chapter player and the assembled player must see identical YUV pixels.
"""
import argparse,hashlib,json,math,sys,subprocess as sp
from pathlib import Path
import reels as r
from reels import D,FPS,N,TAKES,guard
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
from PIL import Image,ImageDraw

POINTS={0:(551,447),95:(1318,489),173:(1434,508),201:(1498,650),251:(436,880),
        542:(1610,844),1038:(914,464),1469:(999,611),1764:(767,481),
        1756:(1545,652),1758:(1545,652),1793:(970,653),1843:(1600,857),1982:(963,548),
        2051:(561,706),2161:(117,800),
        2231:(990,540),2277:(980,506),2447:(1047,599),2629:(887,496)}
DETAILS=(173,1038,1469,1758,1764,1843,2051,2161,2277)

def sha(buf):
    return hashlib.sha256(buf).hexdigest()
def read_n(pipe,count):
    pieces=[]
    while count:
        b=pipe.read(count)
        if not b:raise RuntimeError('Decoder ended early.')
        count-=len(b);pieces.append(b)
    return b''.join(pieces)
def frames(movie,indices,size,late=False):
    # A timestamp just before the requested frame gives an accurate seek
    # even with the fractional presentation times at 60 fps.
    ids=sorted(set(indices));todo=','.join(str(i) for i in ids)
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','1']
    if late:
        if ids!=list(range(ids[0],ids[-1]+1)):raise ValueError('Seek needs a contiguous sample.')
        cmd+=['-ss',f'{max(.0,(ids[0]-.21)/FPS):.9f}']
    cmd+=['-i',str(movie),'-an','-sn']
    if not late:
        expression='+'.join(f'eq(n\\,{i})' for i in ids)
        cmd+=['-vf',f'select={expression}']
    cmd+=['-fps_mode','passthrough','-frames:v',str(len(ids)),'-threads','1','-pix_fmt','yuv420p','-f','rawvideo','-']
    yuv=size[0]*size[1]*3//2
    job=sp.Popen(cmd,stdout=sp.PIPE)
    try:
        for i in ids:
            guard.budget(D)
            yield i,read_n(job.stdout,yuv)
        if job.stdout.read(1):raise ValueError('Excess decoder output.')
    finally:
        job.stdout.close()
        if job.wait():raise RuntimeError('Decoder failed.')
def rgb_frame(raw,size):
    w,h=size
    x=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1',
        '-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','yuv420p','-i','-',
        '-vf','scale=in_range=tv:out_range=pc:in_color_matrix=bt709:flags=bicubic+accurate_rnd,format=rgb24',
        '-frames:v','1','-threads','1','-f','rawvideo','-'],input=raw)
    return np.frombuffer(x,'u1').reshape(h,w,3)
def ssim_phone(A,B):
    # Local SSIM on a compact 16 by 9 view. The nominal signal spans
    # 219 luma code values. Drop the incomplete five-pixel border.
    def small(x):return cv.resize(x,(384,216),interpolation=cv.INTER_AREA)
    def average(x):return cv.GaussianBlur(x,(11,11),1.5)
    x=small(A)-16.;y=small(B)-16.
    a=average(x);b=average(y)
    vx=average(x*x)-a*a;vy=average(y*y)-b*b
    cxy=average(x*y)-a*b
    c1=(.01*219.)**2;c2=(.03*219.)**2
    numerator=(2.*a*b+c1)*(2.*cxy+c2)
    denominator=(a*a+b*b+c1)*(vx+vy+c2)
    return float((numerator/denominator)[5:-5,5:-5].mean(dtype=np.float64))
def quality(reference,raw):
    h,w=reference.shape[:2]
    true=reference.astype('f4')
    target=(true[:,:,0]*.2126+true[:,:,1]*.7152+true[:,:,2]*.0722)*(219./255.)+16.
    actual=np.frombuffer(raw,'u1',w*h).reshape(h,w).astype('f4')
    d=abs(target-actual)
    mse=float(np.mean(d*d,dtype=np.float64))
    return dict(y_psnr_db=round(10.*math.log10(219.*219./max(1.e-10,mse)),3),
        y_mean_abs_codes=round(float(d.mean()),3),y_p99_abs_codes=round(float(np.percentile(d,99.)),3),
        y_ssim_at_384=round(ssim_phone(target,actual),6))
def archive(name,folder):
    report=r.read(D/'out/masters'/f'{name}.json')
    film=D/'out/masters'/report['file']
    if r.digest(film)!=report['sha256']:raise RuntimeError('Assembly hash differs.')
    width=report['width'];height=width*9//16;size=(width,height)
    target=D/'out/reels'
    if report['boundaries']!=list(TAKES):raise RuntimeError('Chapter timing changed.')
    r.inspect(film,width,N,True)
    boundaries={};stills={};samples=[]
    for i,chapter in enumerate(report['chapters']):
        path=target/chapter['movie']
        receipt=target/chapter['receipt']
        m=r.read(receipt);state=m['sequence']
        if r.digest(receipt)!=chapter['receipt_sha256']:raise RuntimeError('Chapter receipt changed.')
        if r.digest(path)!=chapter['sha256'] or m['movie']!=chapter['sha256']:raise RuntimeError('Chapter bytes changed.')
        if r.key(state)!=m['key'] or m['key']!=chapter['id']:raise RuntimeError('Source receipt differs.')
        if r.stamps(state['inputs'])!=state['inputs']:raise RuntimeError('Production inputs changed.')
        first,last=TAKES[i:i+2]
        if (state['first'],state['end'])!=(first,last):raise RuntimeError('Chapter limits changed.')
        if len(m['rgb'])!=last-first:raise RuntimeError('Missing source frame hashes.')
        for part in (range(3),range(last-first-3,last-first)):
            for frame,buf in frames(path,part,size,late=True):
                boundaries[first+frame]=sha(buf)
        for file in m['captures']:
            absolute=int(Path(file).stem.split('.')[-1])
            stills[absolute]=(target/file,m['rgb'][absolute-first])
        print('Checked chapter',chapter['name'],flush=True)
    compare={}
    selected=sorted(set(boundaries)|set(stills))
    cx,cy=404,186
    rows=sorted(set(POINTS)&set(stills))
    if rows:
        gallery=Image.new('RGB',(3*cx,(cy+23)*len(rows)),(13,15,21))
        draw=ImageDraw.Draw(gallery)
    for frame,buf in frames(film,selected,size):
        if frame in boundaries:
            got=sha(buf)
            if got!=boundaries[frame]:raise RuntimeError(f'Pixel change at join frame {frame}')
            compare[frame]=got
        if frame not in stills:continue
        capture,expected=stills[frame]
        source=np.asarray(Image.open(capture).convert('RGB'))
        if sha(source.tobytes())!=expected:raise RuntimeError(f'Raw picture changed at frame {frame}')
        q=quality(source,buf)
        samples.append(dict(frame=frame,rgb_sha256=expected,**q))
        if frame in rows:
            decoded=rgb_frame(buf,size)
            x,y=POINTS[frame]
            x=min(width-cx,max(0,round(x*width/1920.-cx*.5)))
            y=min(height-cy,max(0,round(y*height/1080.-cy*.5)))
            a=source[y:y+cy,x:x+cx];b=decoded[y:y+cy,x:x+cx]
            delta=np.clip(abs(a.astype('i2')-b.astype('i2'))*6,0,255).astype('u1')
            j=rows.index(frame);sy=j*(cy+23)
            for k,img in enumerate((a,b,delta)):
                gallery.paste(Image.fromarray(img),(cx*k,sy))
                text=('Source','Decoded','Absolute RGB difference x6')[k]
                draw.text((cx*k+4,sy+cy+3),f'{frame}    {text}',fill=(219,226,240))
    if compare!=boundaries:raise RuntimeError('Incomplete boundary test.')
    folder.mkdir(exist_ok=True,parents=True)
    if rows:gallery.save(folder/'compression.png')
    summary=dict(sha256=report['sha256'],film=film.name,width=width,height=height,
        boundaries=TAKES,decoded_boundary_hashes=compare,source_frames=samples,
        minimum_y_psnr_db=min(s['y_psnr_db'] for s in samples),
        minimum_y_ssim_at_384=min(s['y_ssim_at_384'] for s in samples))
    r.dump(folder/'picture.json',summary)
    print('Matched',len(compare),'decoded boundaries and',len(samples),'raw captures.',
          summary['minimum_y_psnr_db'],summary['minimum_y_ssim_at_384'],flush=True)
    return film,report,summary
def review(name,script=None,sound=True):
    folder=D/'prev'/f'{name}-review'
    film,report,summary=archive(name,folder)
    if report['score'].get('local'):
        cue_path=None
    else:
        cue_path=D/'out'/report['score']['cues']
        if r.digest(cue_path)!=report['score']['cues_sha256']:raise RuntimeError('Cue map changed.')
        if sound:
            from matches import match
            match(film,0,r.read(cue_path),folder,N)
    if script:
        dest=folder/'decoded'
        args=[sys.executable,'-X','utf8',str(script),str(film),'--out',str(dest),
          '--web','--fps',str(FPS),'--minimum','40','--strict-cadence','--size','1920x1080',
          '--max-peak','-1.2','--width','240','--radius','3','--frame',*[str(x) for x in TAKES[1:-1]]]
        if cue_path:args+=['--cues',str(cue_path)]
        for f in DETAILS:
            x,y=POINTS[f]
            args+=['--detail',str(f),str(x),str(y)]
        with (folder/'review.txt').open('w',encoding='utf8') as out:
            result=sp.run(args,stdout=out,stderr=sp.STDOUT)
        path=dest/'report.json'
        if path.is_file():
            rep=r.read(path)
            print({k:v for k,v in rep.items() if k in ('frames','seconds','loudness','peak','issues')})
        if result.returncode:raise SystemExit(result.returncode)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name')
    parser.add_argument('--review',type=Path)
    parser.add_argument('--picture-only',action='store_true')
    args=parser.parse_args()
    review(args.name,args.review,not args.picture_only)

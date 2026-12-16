"""Compare thin printed detail and the blue book after 4:2:0."""
from pathlib import Path
import sys,time,json,math,subprocess as sp
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import film,verify,master
from paper import S,cv,np,encode
from statistics import mean
FRAMES=[*range(35,42),*range(387,396),*range(416,422),*range(786,794),
        *range(936,944),*range(1092,1099),*range(1163,1173),*range(1871,1879),
        *range(2187,2192),*range(2300,2307),*range(2406,2417),*range(2461,2471),*range(2532,2539)]
LAYERS=[('quick',16,'scale'),('clean',13,'scale'),('direct',10,'scale'),
        ('ink',10,'zscale'),('full',9,'scale')]
INKS={
  'scale':'scale=out_color_matrix=bt709:out_range=tv',
  'zscale':'format=gbrp,zscale=matrix=709:range=limited:filter=spline36:chromal=left'}
def print_all(folder):
    # Reuse already-exposed RGB frames in hand, render only contiguous
    # spans not present in the earlier aperture and optical crop tests.
    stage=film.Movie(1920,2)
    try:
        for i,k in enumerate(FRAMES):
            guard.budget(ROOT)
            name=folder/f'{k}.png'
            if name.exists():continue
            buffer=stage.still(k/60.)
            encode(name,buffer)
            if i%16==0:print(k,guard.report(ROOT),flush=True)
    finally:stage.close()
def record(folder,name,crf,conv):
    dest=folder/(name+'.mp4')
    vf=INKS[conv]+',setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    cmd=['ffmpeg','-hide_banner','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','60',
         '-i','pipe:0','-an','-filter_threads','2','-vf',vf,'-c:v','libx264','-preset','fast','-threads','4','-crf',str(crf),
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movie_timescale','60000',
         '-video_track_timescale','60000','-movflags','+faststart',str(dest)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for k in FRAMES:
            guard.budget(ROOT)
            img=cv.imread(str(folder/f'{k}.png'))
            proc.stdin.write(img)
    finally:
        proc.stdin.close()
        if proc.wait():raise IOError('Encoder exited.')
    if master.inspect(dest,width=1920)!=len(FRAMES):raise ValueError('Wrong number of frames.')
def edges(rgb):
    gray=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
    gradient=cv.morphologyEx(gray,cv.MORPH_GRADIENT,np.ones((3,3),np.uint8))
    # Exclude uniform paper and low-contrast engraved facets.
    active=cv.dilate(gradient,np.ones((5,5),np.uint8))>=24
    colored=cv.subtract(rgb[:,:,2],rgb[:,:,0])>42
    blue=cv.dilate(colored.astype(np.uint8),np.ones((7,7),np.uint8))>0
    return active,blue
def stats(folder,name):
    src=folder/(name+'.mp4')
    sections={}
    for i,(after,duplicate) in enumerate(verify.samples(src,1920)):
        guard.budget(ROOT)
        k=FRAMES[i]
        before=cv.imread(str(folder/f'{k}.png'))[:,:,::-1].copy()
        e=cv.absdiff(before,after)
        outline,blue=edges(before)
        color=outline&blue
        mono=outline&~blue
        stats=verify.delta(before,after)
        for label,idx in [('blue',color),('text',mono)]:
            if not idx.any():continue
            d=e[idx]
            peak=d.max(axis=1)
            hist=np.bincount(peak,minlength=256)
            p99=np.searchsorted(np.cumsum(hist),.99*len(peak))
            stats[label]=dict(pixels=int(len(peak)),mae=round(float(d.mean()),4),
                              p99=int(p99),peak=int(peak.max()),outliers=int((peak>20).sum()))
        sections[k]=stats
        if k in (39,392,420,792,939,1095,1169,1874,2188,2303,2413,2465,2535):
            encode(folder/f'{name}-{k}.png',after)
    total=src.stat().st_size
    overview={'bytes':total,'upper_mib':round(total*film.COUNT/len(FRAMES)/2**20,2)}
    for label in ('blue','text'):
        region=[v[label] for v in sections.values() if label in v]
        px=sum(v['pixels'] for v in region)
        overview[label]=dict(edge_mae=round(sum(v['pixels']*v['mae'] for v in region)/px,4),
            p99=round(mean(v['p99'] for v in region),2),outliers=sum(v['outliers'] for v in region))
    print(name,overview,flush=True)
    (folder/(name+'.json')).write_text(json.dumps({'overview':overview,'frames':sections},indent=2))
if __name__=='__main__':
    tic=time.monotonic()
    folder=S/'stock-a';folder.mkdir(exist_ok=True)
    if not all((folder/f'{k}.png').exists() for k in FRAMES):print_all(folder)
    for name,q,v in LAYERS:
        print(name,round(time.monotonic()-tic,2),flush=True)
        if time.monotonic()-tic>184.:break
        if not (folder/(name+'.mp4')).exists():record(folder,name,q,v)
        if not (folder/(name+'.json')).exists():stats(folder,name)

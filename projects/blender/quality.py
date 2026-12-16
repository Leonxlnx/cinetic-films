"""Compare signed camera originals against an actual decoded MP4.

This is a full-raster encoding check over selected frames. The original
8-bit RGBA is converted once into the exact BT.709 4:2:0 delivery space.
Consequently these metrics cover H.264 picture loss after chroma conversion.
They say nothing about the underlying creative quality of the frame.
"""
from pathlib import Path
import math,sys,subprocess,re,hashlib,time,statistics,argparse,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
from PIL import Image
from render import info,entry,signature,utc

def frames(name,first,end):
    take=P/'frames'/name
    picks=P/'proofs'/name
    paths=[]
    conv=None
    for m in sorted(take.glob('????-????.json')):
        record=json.loads(m.read_text(encoding='utf-8-sig'))
        if 'samples' not in record:continue
        lo,hi=record['start'],record['end']
        if end<=lo or first>=hi:continue
        if [record['width'],record['height']]!=[1920,1080]:
            raise ValueError('Expected native frames')
        args=record['ffmpeg']
        chain=args[args.index('-vf')+1]
        if conv is not None and conv!=chain:raise ValueError('Inconsistent colorspace')
        conv=chain
        for key,d in record['samples'].items():
            f=int(key)
            png=picks/f'{f:04d}.png'
            if not first<=f<end or not png.exists():continue
            if len(paths)%12==0:guard.budget(P,10)
            with Image.open(png) as frame:
                if frame.size!=(1920,1080) or frame.mode!='RGB':raise ValueError(png.name)
                signed=hashlib.sha256(frame.convert('RGBA').tobytes()).hexdigest()
            if d['digest']!=signed:raise ValueError(('Raw frame mismatch',f))
            paths.append((f,png))
    paths.sort(key=lambda t:t[0])
    if not paths or len({t[0] for t in paths})!=len(paths):raise ValueError('Missing or duplicated samples')
    return paths,conv

def parse(path):
    rows={}
    for s in path.read_text().splitlines():
        terms={k:float(v) for k,v in re.findall(r'([a-zA-Z_]+):([-+.0-9eE]+|inf)\b',s)}
        if 'n' in terms:rows[int(terms['n'])]=terms
    return rows

def number(value):return value if math.isfinite(value) else 'infinite'

def compare(name,block=None):
    begin=utc()
    name=entry(name)
    if block:
        a,b=block
        movie=P/'frames'/name/f'{a:04d}-{b:04d}.mp4'
        label='quality-'+movie.stem
    else:
        a,b=0,2700
        movie=P/'final.mp4' if name=='aperture' else P/'proofs'/name/'cut.mp4'
        label='quality'
    track=info(movie)
    if [track['width'],track['height'],int(track['nb_frames'])]!=[1920,1080,b-a]:
        raise ValueError(track)
    root=P/'proofs'/name/label
    root.mkdir(exist_ok=True,parents=True)
    originals,conv=frames(name,a,b)
    # No seek and no presentation reordering. Both streams are numbered at
    # a new common timebase after selecting only the named frame ordinals.
    path=root/'originals.ffconcat'
    path.write_text('ffconcat version 1.0\n'+''.join('file ../'+p.name+'\n' for f,p in originals))
    take='+'.join(f'eq(n\\,{f-a})' for f,p in originals)
    fc=(f'[0:v]select={take},settb=1/60,setpts=N,split[ey][es];'
        f'[1:v]format=rgba,{conv},settb=1/60,setpts=N,split[ry][rs];'
        '[ey][ry]psnr=f=psnr.txt:stats_version=2:repeatlast=0:shortest=1[py];'
        '[es][rs]ssim=f=ssim.txt:repeatlast=0:shortest=1[sy]')
    args=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin',
        '-threads','2','-i',str(movie),'-threads','2','-f','concat','-safe','0','-i',path.name,
        '-filter_complex_threads','2','-filter_complex',fc,'-map','[py]','-map','[sy]',
        '-an','-sn','-dn','-threads','2','-fps_mode','passthrough','-f','null','-']
    print('Comparing',len(originals),'signed 1080p frames in',movie.name,flush=True)
    guard.budget(P,10)
    subprocess.run(args,cwd=root,check=True)
    psnr=parse(root/'psnr.txt')
    ssim=parse(root/'ssim.txt')
    if len(originals)!=len(psnr) or len(psnr)!=len(ssim):raise ValueError((len(originals),len(psnr),len(ssim)))
    rows=[]
    for i,(f,p) in enumerate(originals,1):
        ps=psnr[i];ss=ssim[i]
        rows.append(dict(frame=f,psnr_y=number(ps['psnr_y']),mse_y=ps['mse_y'],
                         ssim_y=ss['Y'],ssim_all=ss['All'],ssim_u=ss['U'],ssim_v=ss['V']))
    error=statistics.mean(r['mse_y'] for r in rows)
    weakest=sorted(rows,key=lambda x:x['ssim_y'])[:7]
    summary=dict(min_ssim_y=weakest[0]['ssim_y'],
                 mean_ssim_y=round(statistics.mean(r['ssim_y'] for r in rows),7),
                 mean_ssim_all=round(statistics.mean(r['ssim_all'] for r in rows),7),
                 overall_psnr_y=round(10*math.log10(255.**2/error),4) if error>0 else 'infinite')
    print(summary,'Lowest Y-SSIM frames',[r['frame'] for r in weakest])
    result=dict(source=str(movie.relative_to(P)),sha256=signature(movie),count=len(rows),start=begin,end=utc(),
                colorspace=conv,tool='FFmpeg psnr and ssim, version 2 PSNR statistics',
                scope='Sampled after BT.709 YUV420 conversion. All measurements at 1920x1080.',
                summary=summary,weakest=weakest,frames=rows)
    (root/'check.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    if summary['min_ssim_y']<.96:raise ValueError('Review the weakest sampled encode before proceeding')
    return result

if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('name',nargs='?',default='aperture')
    q.add_argument('--block',nargs=2,type=int)
    compare(**vars(q.parse_args()))

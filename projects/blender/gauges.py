"""Independent observations from selected decoded frames of Aperture.

These small measurements make the requested controls easy to inspect. They
are distinct from the recording-to-AAC checks in matches.json. A measured
pixel change is not a classification of artistic quality or feature use.
"""
from pathlib import Path
import math,sys,os,time,json,argparse,subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
from render import info,entry,signature,utc
import numpy as np
import direction as D
D.load()
from modeling import RIB_TIMES
from material import color_pick

RIBS=range(207,259)
PICKER=(806,818,828,834,841,847,852,856,862,869,875,882,895)
LAMP=(1208,1209,1249,1250,1263,1271,1280,1289,1293)
LEAVES=(1513,1530,1536,1542,1548,1554,1562,1576,1577,1595,1817,1833,2598,2601,2604,2607,2610,2613,2616,2618)
OPTO=(1964,1965,1966,1967,1971,1974,1978,1983,1988,1994,2000,2013)
END=(2618,2619,2620,2621,2622,2624,2628,2636,2699)
FRAMES=sorted(set(RIBS)|set(PICKER)|set(LAMP)|set(LEAVES)|set(OPTO)|set(END))

def read(path,width,frames=FRAMES):
    if list(frames)!=sorted(set(frames)):raise ValueError('Decode in presentation order')
    N=width*(width*9//16)*3
    frame='+'.join(f'eq(n\\,{f})' for f in frames)
    chain=(f'select={frame},scale=iw:ih:in_range=tv:out_range=pc:in_color_matrix=bt709:'
           'flags=lanczos+accurate_rnd+full_chroma_int,format=rgb24')
    command=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-threads','2','-i',str(path),
             '-map','0:v:0','-an','-sn','-dn','-filter_threads','2','-vf',chain,
             '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    with subprocess.Popen(command,stdout=subprocess.PIPE,bufsize=2**20) as pipe:
        for i,k in enumerate(frames):
            if i%18==0:guard.budget(P,10)
            chunk=pipe.stdout.read(N)
            if len(chunk)!=N:raise EOFError(k)
            yield k,np.frombuffer(chunk,'u1').reshape(-1,width,3)
        if pipe.stdout.read(1) or pipe.wait()!=0:raise ValueError('Selected presentation ordinals')

def patch(image,center,extent):
    x,y=center;w,h=extent;scale=image.shape[1]/1920.
    x0,x1,y0,y1=[round(q*scale) for q in (x-w/2.,x+w/2.,y-h/2.,y+h/2.)]
    if min(x0,y0)<0 or x1>image.shape[1] or y1>image.shape[0] or x0>=x1 or y0>=y1:
        raise ValueError((x0,x1,y0,y1,center,extent))
    return image[y0:y1,x0:x1,:]

def luma(x):
    return .2126*x[...,0]+.7152*x[...,1]+.0722*x[...,2]
def rgb(x):return np.median(x.reshape(-1,3),axis=0).round().astype(int).tolist()
def median(x):return round(float(np.median(luma(x))),1)
def frac(x):return round(float(np.mean(x)),6)
def center(p):
    # The same projection and moving front-cell pivot as the source model.
    return p.project(D.SLIT-D.vec(0.,p.slide+p.cell,0.))

def measured_count(im):
    # Each new raised rib has two orange selection edges. A median over
    # horizontal lines ignores isolated chroma rounding and the curved ends.
    edges=patch(im,(475.,610.),(930.,222.)).astype('i2')
    r,g,b=edges.transpose(2,0,1)
    orange=((r-g)>18)&((r-b)>57)&(g-b>22)
    clusters=np.count_nonzero(orange[:,1:]&~orange[:,:-1],axis=1)
    return int(np.median(clusters))

def inspect(path,out):
    stream=info(path)
    w=stream['width']
    if stream['nb_frames']!='2700' or stream['avg_frame_rate']!='60/1':raise ValueError(stream)
    print('Reading',len(FRAMES),'camera and control observations from',path.name,w,'px',flush=True)
    stats=dict(start=utc(),sha256=signature(path),width=w,
               method='Selected decoded presentation frames. RGB estimates use BT.709 video to full-range conversion.',
               array=[],base_color=[],lamp=[],diaphragm=[],front_glass=[],credit=[])
    prev=None
    for f,im in read(path,w):
        p=D.find(f).fn(f,float(f)).p
        if f in RIBS:
            n=measured_count(im)
            cell=patch(im,(1593.,481.),(52.,43.)).astype('i2')
            delta=0. if prev is None else float(np.mean(np.abs(cell-prev)))
            stats['array'].append(dict(frame=f,edge_pairs=n/2.,count_cell_delta=round(delta,3)))
            prev=cell
        if f in PICKER:
            sampled=rgb(patch(im,(504.,898.),(25.,22.)))
            h=D.hex_(*color_pick(f))
            nominal=[int(h[i:i+2],16) for i in (0,2,4)]
            sample=rgb(patch(im,(1243.,300.),(89.,49.)))
            stats['base_color'].append(dict(frame=f,target_rgb=nominal,decoded_rgb=sampled,lit_grip_rgb=sample))
        if f in LAMP:
            anchor=p.project((-24.,-15.75,19.5))
            plate=patch(im,anchor,(26.,32.))
            stats['lamp'].append(dict(frame=f,center=anchor.round(2).tolist(),shell_median=median(plate)))
        if f in LEAVES:
            c=center(p)
            side=7.*p.focal/p.dist
            plate=patch(im,c,(side,side))
            row=dict(frame=f,center=c.round(2).tolist(),central_median=median(plate),
                     dark_fraction=frac(luma(plate)<28.))
            if 1530<=f<1618:row['field_rgb']=rgb(patch(im,(1492.,571.),(30.,18.)))
            stats['diaphragm'].append(row)
        if f in OPTO:
            c=center(p)
            side=18.*p.focal/p.dist
            plate=patch(im,c,(side,side))
            y=luma(plate)
            stats['front_glass'].append(dict(frame=f,center=c.round(3).tolist(),
                median=median(plate),p99=round(float(np.percentile(y,99.)),2),
                highlight_fraction=frac(y>130.)))
        if f in END:
            a=im[::4,::4]
            y=luma(a)
            stats['credit'].append(dict(frame=f,median=median(a),bright_fraction=frac(y>250.),
                                          dark_fraction=frac(y<96.)))
    observed=[x['frame'] for i,x in enumerate(stats['array']) if not i or x['edge_pairs']!=stats['array'][i-1]['edge_pairs']]
    cell=sorted(r['frame'] for r in sorted(stats['array'][1:],key=lambda x:-x['count_cell_delta'])[:11])
    agree=[x['edge_pairs'] for x in stats['array'] if x['frame'] in observed]==list(range(1,13))
    nominal=np.array([r['target_rgb'] for r in stats['base_color']])
    rgb_read=np.array([r['decoded_rgb'] for r in stats['base_color']])
    stat=dict(edge_changes=observed,largest_cell_changes=cell,requested=list(RIB_TIMES),
         all_twelve_pairs_in_order=agree,array_changes_on_expected_frames=observed==list(RIB_TIMES),
         count_changes_on_expected_frames=cell==list(RIB_TIMES[1:]),
         max_swatch_channel_difference=int(np.max(np.abs(nominal-rgb_read))))
    stats['summary']=stat
    stats['ended']=utc()
    out.write_text(json.dumps(stats,indent=2,allow_nan=False))
    print(stat)
    print('Shell levels',[(x['frame'],x['shell_median']) for x in stats['lamp']])
    print('Diaphragm levels',[(x['frame'],x['central_median']) for x in stats['diaphragm']])
    print('Front glass',[(x['frame'],x['p99']) for x in stats['front_glass']])
    print('Color endpoint',stats['base_color'][-1])

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--reel')
    ns=a.parse_args()
    d=P/'proofs'/entry(ns.reel or 'aperture')
    movie=d/'cut.mp4' if ns.reel else P/'final.mp4'
    inspect(movie,d/'gauges.json')

"""Read the actual joined H.264. Compare its pictures with pre-encoder RGB.

A second pass using --control re-exposes both sides of each section at the
nominal times from the frozen source, independent of the production process.
"""
from pathlib import Path
from argparse import ArgumentParser
import sys,time,json,subprocess as sp,statistics,math
from fractions import Fraction
import master
from master import SCRATCH,BASE,END,FPS,guard,load,save,hash_file
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
def encode(path,image,quality=97):
    if path.exists():raise FileExistsError(path)
    if not cv.imwrite(str(path),image[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,quality]):
        raise IOError(path)
def contact(pictures,ids,n,width):
    h=width*9//16
    output=np.full((math.ceil(len(ids)/n)*(h+21),n*(width+4),3),16,np.uint8)
    for k,i in enumerate(ids):
        x=(k%n)*(width+4);y=(k//n)*(h+21)
        output[y:y+h,x:x+width]=cv.resize(pictures[i],(width,h),interpolation=cv.INTER_AREA)
        cv.putText(output,f'{i:04}   {i/FPS:6.3f} s',(x+5,y+h+16),0,.41,(220,222,215),1,16)
    return output
def delta(before,after):
    a=cv.cvtColor(before,cv.COLOR_RGB2GRAY)
    b=cv.cvtColor(after,cv.COLOR_RGB2GRAY)
    luma=cv.absdiff(a,b)
    hist=np.bincount(luma.reshape(-1),minlength=256)
    high=int(np.argmax(np.cumsum(hist)>luma.size*.995))
    window=cv.boxFilter(luma,-1,(32,32))
    _,maxdev,_,(x,y)=cv.minMaxLoc(window)
    mse=round(float(np.dot(hist,np.arange(256,dtype='d')**2)/luma.size),6)
    return dict(mae=round(float(cv.mean(luma)[0]),6),mse=mse,p995=high,worst_32=int(maxdev),
                x=x,y=y,peak_error=int(luma.max()),changed=int(luma.size-hist[0]),
                channels_mae=[round(float(i),6) for i in cv.mean(cv.absdiff(before,after))[:3]])
def compare(frame,source,result,d):
    w=min(392,source.shape[1]);h=min(234,source.shape[0])
    x=min(source.shape[1]-w,max(0,d['x']-w//2))
    y=min(source.shape[0]-h,max(0,d['y']-h//2))
    a=source[y:y+h,x:x+w]
    b=result[y:y+h,x:x+w]
    boost=cv.convertScaleAbs(cv.absdiff(a,b),alpha=5.)
    info=np.full((24,w*3,3),17,np.uint8)
    words=[f"{frame:04} original   ({x}, {y})",f"observed   MAE {d['mae']:.3f}","absolute difference  x5"]
    for i,word in enumerate(words):
        cv.putText(info,word,(w*i+5,16),0,.44,(247,232,210),1,16)
    return np.vstack((info,np.hstack((a,b,boost))))
def packets(video,receipt):
    raw=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_streams',
        '-show_entries','packet=pts,dts,duration,flags:stream=time_base','-of','json',str(video)])
    info=json.loads(raw)
    scale=Fraction(info['streams'][0]['time_base'])*FPS
    pkts=info['packets']
    assert len(pkts)==END
    dts=[i['dts'] for i in pkts]
    pts=sorted(i['pts'] for i in pkts)
    if any(b<=a for a,b in zip(dts,dts[1:])):raise ValueError('Decode timestamps.')
    if any(k*scale!=n for n,k in enumerate(pts)):raise ValueError('Presentation timestamps.')
    if any(i['duration']*scale!=1 for i in pkts):raise ValueError('Packet duration.')
    sync=sorted(int(i['pts']*scale) for i in pkts if 'K' in i['flags'])
    independent=all(r['first'] in sync for r in receipt['sections'])
    return {'seconds':END/FPS,'count':len(pkts),'step_s':str(Fraction(1,FPS)),
            'keyframes':sync,'each_section_random_access':independent}
def paths(edition):
    base=master.destination(edition)
    meta=load(base/'plan.json')
    receipt=load(base/'receipt.json')
    if hash_file(base/'plan.json')!=receipt['plan_sha256']:raise ValueError('Production settings changed.')
    if receipt['sections']!=master.sections(base):raise ValueError('Changed section.')
    files={}
    for entry in receipt['sections']:
        f=entry['first']
        for original in entry['originals']:
            files[int(Path(original).stem)]=base/f'shot-{f:04d}'/original
    return base,meta,receipt,files
def board_rows(out,seq,receipt):
    plan=[
      ('story',[0,18,42,86,147,180,200,215,240,272,312,321,344,373,392,447,490,519,535,557,582,656,721,
                753,781,793,801,819,842,875,915,931,962,993,1012,1044,1062,1092,1118,1144,1169,1183,
                1201,1226,1266,1291,1308,1367,1418,1428,1441,1487,1517,1567,1599,1611,1638,1658,1680,
                1691,1702,1726,1783,1799,1818,1849,1873,1884,1922,1974,1997,2009,2032,2067,2070,2100,
                2150,2186,2208,2222,2241,2276,2282,2291,2299,2304,2314,2377,2398,2415,2436,2450,2480,2535,2687],5,288),
      ('counter',range(0,150,5),5,304),('dot',range(155,215,2),5,304),
      ('typing',range(216,258,2),4,344),('choose',range(283,351,2),5,304),
      ('prompt',range(354,477,4),5,304),('send',range(480,554,2),4,344),
      ('return',range(531,555),4,336),('dialogue',range(552,720,6),4,336),
      ('seven',range(718,778,2),5,304),('ruler',range(778,817),5,304),
      ('plate',range(820,910,3),5,304),('first_pair',range(910,964,2),4,336),
      ('second_pair',range(964,1043,2),5,304),('faces',range(1044,1148,3),5,304),
      ('addition',range(1148,1205,2),4,336),('twenty_five',range(1204,1310,3),5,304),
      ('turn',range(1311,1429,4),5,304),('powers',range(1430,1540,3),5,304),
      ('three',range(1540,1610,2),5,304),('four',range(1611,1674,2),4,336),
      ('five',range(1675,1754,2),5,304),('align',range(1752,1857,3),5,304),
      ('two',range(1858,1892),5,304),('product',range(1892,1996,3),5,304),
      ('length',range(1994,2053,2),5,304),('reverse',range(2054,2084),5,304),
      ('answer',range(2082,2191,4),4,336),('split',range(2184,2242,2),5,304),
      ('student',range(2240,2316,2),5,304),('leaf',range(2375,2443,2),5,304),
      ('title',range(2440,2541,3),5,304),('end',[2530,2544,2580,2611,2633,2650,2668,2687],4,352)]
    joins=[r['first'] for r in receipt['sections'][1:]]
    for j in range(0,len(joins),7):
        ids=[t for k in joins[j:j+7] for t in (k-2,k-1,k,k+1) if 0<=t<len(seq)]
        plan.append((f'joins-{j//7:02}',ids,4,352))
    for title,ids,cols,width in plan:
        guard.budget(BASE)
        encode(out/(title+'.jpg'),contact(seq,list(ids),cols,width))
def samples(video,w):
    vf=f'scale={w}:{w*9//16}:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos+accurate_rnd,format=rgb24'
    proc=sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(video),'-map','0:v:0','-an','-sn',
         '-filter_threads','1','-vf',vf,'-fps_mode','passthrough','-threads','1','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    stride=w*(w*9//16)*3
    previous=None
    try:
        while True:
            data=proc.stdout.read(stride)
            if not data:break
            if len(data)!=stride:raise IOError('Short RGB frame.')
            yield np.frombuffer(data,np.uint8).reshape((w*9//16,w,3)),data==previous
            previous=data
    finally:
        proc.stdout.close()
        if proc.wait():raise IOError('FFmpeg decode.')
def decode(edition,video,out):
    base,meta,receipt,files=paths(edition)
    w=meta['recipe']['width']
    if hash_file(video)!=receipt['master_sha256']:raise ValueError('Unexpected master.')
    if master.inspect(video,width=w)!=END or master.inspect(video,'a')!='aac':raise ValueError('Stream.')
    packet_info=packets(video,receipt)
    out.mkdir(exist_ok=True,parents=True)
    stats=[]
    exact=[]
    movie=[]
    check={}
    comparisons=[]
    t0=time.monotonic()
    t=t0
    for i,(rgb,duplicate) in enumerate(samples(video,w)):
        if i%48==0:guard.budget(BASE)
        if time.monotonic()-t>20.:
            print(i,END,guard.report(BASE),flush=True)
            t=time.monotonic()
        if duplicate:exact.append(i)
        small=cv.resize(rgb,(384,216),interpolation=cv.INTER_AREA)
        luma=cv.cvtColor(small,cv.COLOR_RGB2GRAY)
        hist=np.bincount(luma.reshape(-1),minlength=256)/luma.size
        motion=cv.cvtColor(cv.absdiff(movie[-1],small),cv.COLOR_RGB2GRAY) if i else np.zeros_like(luma)
        motion_hist=np.bincount(motion.reshape(-1),minlength=256)/motion.size
        stats.append(dict(frame=i,luma=round(cv.mean(luma)[0],3),motion=round(cv.mean(motion)[0],4),
                     changed_8bit=round(float(1.-motion_hist[:4].sum()),6),
                     dark=round(float(hist[:9].sum()),5),bright=round(float(hist[249:].sum()),5)))
        movie.append(small)
        if i in files:
            prior=cv.imread(str(files[i]),cv.IMREAD_COLOR)[:,:,::-1].copy()
            d=delta(prior,rgb)
            check[i]=d
            comparisons.append((d['worst_32'],d['mae'],i,compare(i,prior,rgb,d)))
    if len(movie)!=END or files.keys()!=check.keys():raise ValueError('Wrong number of decoded pictures.')
    samples_by_importance=sorted(comparisons,reverse=True)
    for i in range(0,15,5):
        cols=samples_by_importance[i:i+5]
        if cols:encode(out/f'largest-{i//5}.jpg',np.vstack([k[-1] for k in cols]),99)
    by_frame={k[2]:k[-1] for k in comparisons}
    for title,frames in [('ui',[217,266,312,348,457,496,518,528,543,613,674,1197,1226,1282,1347,2276,2314,2387,2502,2611]),
                         ('surfaces',[0,49,82,179,786,792,797,824,842,931,992,1082,1158,1167,1172,1486,1593,1685,1870,1878,1997,2067,2186,2282,2449])]:
        group=[by_frame[i] for i in frames if i in by_frame]
        for j in range(0,len(group),5):encode(out/f'{title}-{j//5}.jpg',np.vstack(group[j:j+5]),99)
    board_rows(out,movie,receipt)
    by_motion=sorted(stats,key=lambda k:k['motion'],reverse=True)
    summary={'edition':edition,'master_sha256':receipt['master_sha256'],'elapsed':round(time.monotonic()-t0,3),
             'video':packet_info,'decoded_frames':len(movie),'dimensions':[w,w*9//16],
             'audio':'AAC stereo 48 kHz, starts at 0 and lasts 44.80 seconds',
             'rgb_duplicates':exact,'phone_width':384,'highest_motion':[m['frame'] for m in by_motion[:12]],
             'darkest':min(stats,key=lambda k:k['luma']),'brightest':max(stats,key=lambda k:k['luma']),
             'compression':{'witness_count':len(check),'mean_mae':round(statistics.mean(v['mae'] for v in check.values()),5),
                    'worst_mae':max(v['mae'] for v in check.values()),'worst_block':max(v['worst_32'] for v in check.values()),
                    'by_frame':check}}
    save(out/'frames.json',stats)
    save(out/'decoded.json',summary)
    print('Decoded',len(movie),'master frames. Duplicate RGB frames',exact[:45],len(exact),'total',flush=True)
    print('Pre-encoder comparisons',{k:v for k,v in summary['compression'].items() if k!='by_frame'},flush=True)
    print('Motion',summary['highest_motion'],'time',summary['elapsed'],flush=True)
def control(edition,out,full=False,selected=None):
    base,meta,receipt,files=paths(edition)
    sealed=base/'sealed'
    if master.project_record(sealed)!=meta['hashes']:raise ValueError('Frozen renderer changed.')
    if master.external(load(sealed/'sources.json'),meta['audio']['kind']=='recordings')!=meta['external']:
        raise ValueError('Assets changed.')
    sys.path.insert(0,str(sealed))
    from film import Movie
    recipe=meta['recipe']
    ids=set()
    inherited=[]
    for section in receipt['sections']:
        start,stop=section['first'],section['stop']
        if section['picture_source']!=meta['picture_source']:
            inherited.append([start,stop])
            continue
        if full:ids.update(k for k in files if start<=k<stop)
        else:ids.update(i for i in (start,start+1,stop-2,stop-1) if start<=i<stop)
    if selected:ids=ids.intersection(selected)
    stats={}
    pairs=[]
    t0=time.monotonic()
    stage=Movie(recipe['width'],recipe['quality'],recipe['engine'])
    try:
        for i,k in enumerate(sorted(ids)):
            guard.budget(BASE)
            raw=stage.still(k/FPS,None)
            witness=cv.imread(str(files[k]))[:,:,::-1].copy()
            d=delta(witness,raw)
            stats[k]=d
            if i%15==0:print('Control',k,i+1,'of',len(ids),d['mae'],round(time.monotonic()-t0,1),guard.report(BASE),flush=True)
            if d['peak_error'] or d['channels_mae']!=[0.,0.,0.]:
                pairs.append((d['worst_32'],d['mae'],k,compare(k,witness,raw,d)))
    finally:stage.close()
    out.mkdir(exist_ok=True,parents=True)
    if pairs:encode(out/'independent.jpg',np.vstack([p[-1] for p in sorted(pairs,reverse=True)[:5]]),99)
    report={'edition':edition,'master_sha256':receipt['master_sha256'],'independent_frames':len(stats),
            'elapsed':round(time.monotonic()-t0,3),'bit_identical':len(stats)-len(pairs),
            'maximum_mae':max((v['mae'] for v in stats.values()),default=0.),
            'maximum_32px_block':max((v['worst_32'] for v in stats.values()),default=0),
            'inherited_sections':inherited,'measurements':stats}
    save(out/'absolute.json',report)
    print({k:v for k,v in report.items() if k!='measurements'},flush=True)
if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('edition')
    a.add_argument('--movie',type=Path)
    a.add_argument('--out',type=Path)
    a.add_argument('--control',action='store_true')
    a.add_argument('--all',action='store_true')
    a.add_argument('--audio',action='store_true')
    a.add_argument('--frames',type=int,nargs='+')
    p=a.parse_args()
    base=master.destination(p.edition)
    out=p.out or SCRATCH/(p.edition+'-proof')
    video=p.movie or base.with_suffix('.mp4')
    if p.control:control(p.edition,out/'controls',p.all,p.frames)
    else:
        decode(p.edition,video,out/'picture')
        if p.audio:
            from match_audio import test
            test(video,p.edition,out/'audio')

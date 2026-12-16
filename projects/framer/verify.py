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
      ('story',[0,15,44,76,108,195,223,246,278,365,419,439,454,474,486,511,534,564,682,720,757,827,893,930,
                952,968,990,1008,1072,1118,1147,1164,1189,1257,1312,1344,1358,1372,1401,1429,1441,1457,1488,1521,
                1543,1569,1611,1669,1705,1732,1742,1754,1782,1831,1874,1899,1910,1919,1920,1932,1948,1974,1987,2017,
                2036,2068,2108,2134,2188,2238,2264,2272,2304,2353,2379,2406,2429,2443,2456,2591],5,288),
      ('press',range(0,148,5),5,304),('type',range(150,264,4),5,304),
      ('sample',range(300,440,5),4,344),('galley',range(430,550,4),5,304),
      ('publish',range(646,842,7),4,344),('seam',range(834,942,3),4,344),
      ('feed',range(938,1010,2),4,336),('cover',range(1008,1185,6),5,304),
      ('river',range(1184,1313,6),4,336),('arch',range(1312,1376,2),4,352),
      ('sentence',range(1378,1530,5),4,336),('long',range(1528,1704,6),5,304),
      ('mesa',range(1710,1810,4),5,304),('tributary',range(1808,1900,3),4,352),
      ('stem',range(1899,1931),4,352),('wet',range(1930,2035,3),5,304),
      ('dry',range(2034,2144,4),4,336),('narrow',range(2227,2311,3),4,336),
      ('slot',range(2260,2284),4,352),('peel',range(2353,2461,3),4,352),
      ('mark',[2447,2453,2454,2455,2473,2508,2549,2591],4,352)]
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
def certify(edition,video):
    # A pure remux may regularise decoding times around a short checkpoint.
    # Prove equality of the compressed data and presentation time of every
    # picture and audio packet, not just of the marginal frame count.
    base=master.destination(edition)
    original=base.with_suffix('.mp4')
    expected=load(base/'receipt.json')['master_sha256']
    if hash_file(video)==expected:return
    if hash_file(original)!=expected:raise ValueError('Original movie changed.')
    def content(path,kind):
        raw=sp.check_output(['ffprobe','-v','error','-select_streams',kind+':0',
             '-show_packets','-show_streams','-show_data_hash','SHA256',
             '-show_entries','packet=pts,data_hash,flags,size:stream=time_base,extradata_hash',
             '-of','json',str(path)])
        data=json.loads(raw)
        if not data['packets'] or not all('data_hash' in p for p in data['packets']):
            raise ValueError('Missing compressed packet hashes.')
        return data
    for kind in ('v','a'):
        if content(original,kind)!=content(video,kind):raise ValueError('Changed stream '+kind)
    print('All video and audio packet hashes and PTS match',expected,flush=True)
def decode(edition,video,out):
    base,meta,receipt,files=paths(edition)
    w=meta['recipe']['width']
    certify(edition,video)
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
    for title,frames in [('ui',[215,247,328,385,421,486,788,891,906,964]),
                         ('surfaces',[0,76,1159,1257,1344,1488,1747,1905,1920,1948,2272,2406])]:
        group=[by_frame[i] for i in frames if i in by_frame]
        for j in range(0,len(group),5):encode(out/f'{title}-{j//5}.jpg',np.vstack(group[j:j+5]),99)
    board_rows(out,movie,receipt)
    by_motion=sorted(stats,key=lambda k:k['motion'],reverse=True)
    summary={'edition':edition,'master_sha256':hash_file(video),'source_sha256':receipt['master_sha256'],'elapsed':round(time.monotonic()-t0,3),
             'video':packet_info,'decoded_frames':len(movie),'dimensions':[w,w*9//16],
             'audio':'AAC stereo 48 kHz, starts at 0 and lasts 43.20 seconds',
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

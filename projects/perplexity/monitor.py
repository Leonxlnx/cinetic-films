"""Decoded picture checks. All contact sheets are drawn from the actual MP4."""
from machine import *
from media import *
from studio import require_gate
from math import ceil
import numpy as np
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
from PIL import Image,ImageDraw
from collections import defaultdict
from cadence import Meter
import bridge_read
import zlib

from spray import HOLD
LOCK=int(HOLD)
POSTER=92
ALTERNATES=(24,92,210,697,1576,2150,2383)
STRIPS={
 'question':[0,8,11,16,24,39,42,43,48,54,69,105,129,137,142,147,153,160,169,179,210,241,253,254],
 'evidence':[259,264,269,282,296,319,333,349,390,404,420,436,471,487,491,495,499,503,508,513,521,536,560,606],
 'film':[608,617,628,638,645,650,656,663,675,698,708,713,717,722,729,739,750,762,778,783,794,804,814,828],
 'computer':[839,858,873,879,886,895,914,943,981,1017,1027,1028,1049,1070,1086,1100,1106,1114,1120,1128,1136,1144,1167,1185],
 'light':[1186,1216,1258,1285,1323,1354,1355,1368,1386,1387,1405,1418,1434,1464,1481,1482,1506,1520,1543,1578,1622,1662,1719,1810],
 'return':[1751,1789,1798,1803,1838,1861,1862,1886,1908,1930,1976,2022,2058,2065,2069,2072,2077,2086,2107,2123,2170,2198,2199,2294],
 'puncture':[2325,2326,2358,2394,2419,2420,2423,2432,2443,2454,2474,2489,2504,2508,2516,2526,2533,2540,2547,2558,2572,LOCK,2636,2699],
}
def frames(path,w,chosen=None,start=None):
    """Stream selected RGB pictures without writing any uncompressed file."""
    cmd=[FFMPEG,'-nostdin','-hide_banner','-xerror','-v','error','-err_detect','explode',
         '-threads','2','-filter_threads','1']
    if start is not None:cmd+=['-ss',f'{start/60.:.9f}']
    cmd+=['-i',path,'-map','0:v:0','-an','-sn']
    scale=READ_FILTER.replace('iw:ih',f'{w}:{w*9//16}')
    if w<960:scale=scale.replace('flags=accurate_rnd','flags=area+accurate_rnd')
    select=''
    if chosen is not None:
        expr='+'.join(f'eq(n\\,{i})' for i in sorted(chosen))
        select='select='+expr+','
    cmd+=['-vf',select+scale,'-fps_mode','passthrough',
          '-c:v','rawvideo','-pix_fmt','rgb24','-threads:v','1']
    if start is not None:cmd+=['-frames:v','1']
    elif chosen is not None:cmd+=['-frames:v',str(len(chosen))]
    cmd+=['-f','rawvideo','pipe:1']
    proc=sp.Popen([str(q) for q in cmd],stdout=sp.PIPE,stderr=sp.PIPE,creationflags=HIDDEN)
    n=3*w*(w*9//16)
    try:
        while True:
            raw=proc.stdout.read(n)
            if not raw:break
            if len(raw)<n:raise RuntimeError(f'Short frame {len(raw)}/{n}')
            yield np.frombuffer(raw,'u1').reshape(w*9//16,w,3)
        log=proc.stderr.read().decode('utf-8','replace')
        rc=proc.wait()
        if rc or log.strip():raise RuntimeError((rc,log[-1760:]))
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait()
        proc.stderr.close()
        proc.stdout.close()

def sheet(pictures,marks,path,cols=4,width=None,labels=True):
    take=[(m,pictures[m]) for m in marks if m in pictures]
    if not take:return
    cols=min(len(take),cols)
    h,w=take[0][1].shape[:2]
    W=width or w
    H=round(h*W/w)
    pad=16 if labels else 0
    blank=Image.new('RGB',(W*cols,(H+pad)*ceil(len(take)/cols)),(31,35,34))
    pen=ImageDraw.Draw(blank)
    for k,(m,data) in enumerate(take):
        pic=Image.fromarray(data)
        if width:pic=pic.resize((W,H),Image.Resampling.LANCZOS)
        x=k%cols*W
        y=k//cols*(H+pad)
        blank.paste(pic,(x,y))
        if pad:pen.text((x+4,y+H+1),str(m),(238,236,230))
    blank.save(path,quality=96,subsampling=0)
def same_spans(distances,threshold=.00005):
    result=[]
    origin=None
    for i,_,prop,_ in distances:
        if prop<threshold:
            if origin is None:origin=i-1
        else:
            if origin is not None and i-origin>=5:result.append([origin,i-1])
            origin=None
    if origin is not None:result.append([origin,distances[-1][0]])
    return result
def silhouette(pic):
    y,x=np.nonzero(np.min(pic,axis=2)>144)
    if not len(x):return None
    box=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
    ox=(box[0]+box[2]+1-pic.shape[1])*.5
    oy=(box[1]+box[3]+1-pic.shape[0])*.5
    return dict(extrema=box,offset=[ox,oy],white=len(x))
def decoded_sheet(path,plan):
    require_gate()
    target=plan.root/'review'
    target.mkdir(exist_ok=True,parents=True)
    a,b=plan.edges[0],plan.edges[-1]
    cuts=json.loads((P/'edit.json').read_text())
    cues=json.loads((P/'cues.json').read_text())
    anchors=[d['frame'] for d in cues]
    inspect=[d['sample'] for d in cuts]
    overview=list(range(a,b,90 if b-a>1000 else 15))
    keep=set(inspect+anchors+overview+list(ALTERNATES))
    for src in STRIPS.values():keep.update(src)
    saved={}
    exposure=Meter(a)
    last=None
    distances=[]
    mark=[]
    for i,pic in enumerate(frames(path,320),a):
        exposure.add(i,pic)
        if i in keep:saved[i]=pic
        if last is not None:
            diff=cv2.absdiff(pic,last)
            maxd=cv2.max(cv2.max(diff[:,:,0],diff[:,:,1]),diff[:,:,2])
            n=pic.shape[0]*pic.shape[1]
            pix=cv2.countNonZero(cv2.threshold(maxd,21,255,cv2.THRESH_BINARY)[1])/n
            distances.append((i,round(float(np.mean(diff)),4),round(pix,6),int(maxd.max())))
        if i>=LOCK:mark.append(silhouette(pic))
        last=pic
        if not i%480:print('Inspection position',i,heartbeat(),flush=True)
    assert i==b-1,i
    sheet(saved,overview,target/'overview.jpg',cols=5)
    sheet(saved,inspect,target/'edit.jpg',cols=4)
    sheet(saved,anchors,target/'sounds.jpg',cols=5)
    for label,seq in STRIPS.items():sheet(saved,seq,target/(label+'.jpg'))
    if plan.key=='sequence':
        extra=[k for k in sorted(saved) if a<=k<b]
        sheet(saved,extra,target/'sequence.jpg',cols=5)
    if plan.key=='preview':
        bridge_read.preview(target,path,plan.width,frames,sheet)
    jsonfile(target/'motion.json',distances)
    changes=sorted(distances,key=lambda row:-row[2])
    major=[]
    for z in changes:
        if all(abs(z[0]-t[0])>11 for t in major):major.append(z)
        if len(major)==20:break
    report=dict(count=i+1-a,largest_changes=major,quiet_ranges=same_spans(distances))
    report['tenths']=exposure.finish(target,cuts)
    if mark:
        report.update(last_silhouette=mark[-1],final_hold=[LOCK,2699],
                      stable_contour=all(p and p['extrema']==mark[-1]['extrema'] for p in mark))
    print(heartbeat(),'Preview contours',report.get('last_silhouette'),'largest cuts',major[:7],flush=True)
    jsonfile(target/'summary.json',report)
    return report

def native(path,plan):
    require_gate()
    assert plan.key=='master' and plan.width==1920
    target=plan.root/'review'
    windows=json.loads((P/'details.json').read_text())
    checks=defaultdict(list)
    for f,x,y in windows:
        for i in (f-2,f,f+2):
            checks[i].append((f,x,y))
    special={0,43,254,608,1028,1387,1862,2326,LOCK,2699,*ALTERNATES}
    inserts=bridge_read.Frames()
    wanted=sorted(set(checks)|special|bridge_read.SELECTED)
    detail={}
    marks=[]
    posters={}
    checksums={}
    exact={}
    count=0
    for pic in frames(path,1920,wanted):
        t=wanted[count]
        count+=1
        inserts.add(t,pic)
        if t in ALTERNATES:
            posts=Image.fromarray(pic)
            if t==POSTER:
                posts.save(P/'poster.jpg',quality=98,subsampling=0,optimize=True)
            posters[t]=np.asarray(posts.resize((640,360),Image.Resampling.LANCZOS))
        if t in (LOCK,2699):
            exact[t]=silhouette(pic)
            assert max(abs(u) for u in exact[t]['offset'])<=1.,exact[t]
        if t==2699:
            Image.fromarray(pic).save(target/'last-frame.png',compress_level=3)
            exact['background_rgb']=np.median(pic[:35,:110,:],axis=(0,1)).tolist()
        if t in special:
            checksums[t]=zlib.crc32(memoryview(pic).cast('B'))
        for base,x,y in checks[t]:
            w,h=420,200
            x0=max(0,min(1920-w,x-w//2))
            y0=max(0,min(1080-h,y-h//2))
            detail[(base,t)]=pic[y0:y0+h,x0:x0+w].copy()
            marks.append((base,t))
        if count%16==0:print(heartbeat(),'Full-size checks',count,flush=True)
    assert count==len(wanted),count
    inserts.write(target,sheet)
    for j in range(0,len(marks),15):
        sheet(detail,sorted(marks)[j:j+15],target/f'details-{1+j//15}.jpg',cols=3)
    sheet(posters,ALTERNATES,target/'posters.jpg',cols=2)
    # Independent random access, including the first image after five
    # chapter joins, must reproduce each exact sequentially decoded frame.
    for t in [43,254,608,1028,1387,1862,2326,LOCK]:
        candidate=list(frames(path,1920,start=t))
        assert len(candidate)==1
        digest=zlib.crc32(memoryview(candidate[0]).cast('B'))
        assert checksums[t]==digest,(t,checksums[t],digest)
    exact['seek_test']='all selected joins matched sequential RGB bytes'
    exact['poster']={'frame':POSTER,'bytes':(P/'poster.jpg').stat().st_size,'sha256':file_sha(P/'poster.jpg')}
    jsonfile(target/'native.json',exact)
    print('Mark and poster',exact,flush=True)
    return exact

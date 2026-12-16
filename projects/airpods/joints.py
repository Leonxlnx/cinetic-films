"""Verify every assembly joint against independently rendered production frames.

This is a display-domain test. The Rec. 709 limited-range movie is decoded to RGB
through FFmpeg. Active-picture luminance and true-size RGB crops are compared
against new exposures at the same absolute frame positions.
"""
from pathlib import Path
import sys,argparse,math,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget,report
gentle()
from masterplan import inputs
from masterplan import PATH,file_hash,timing,LENGTH,valid,save
from master import verify
from cut import Film
from vision import sample
from dailies import Strip
from PIL import Image,ImageDraw
import numpy as np
import cv2 as cv
cv.setNumThreads(2)

# Native witnesses. Values are pixel centers in the original 1920x1080 film.
WITNESSES={
    0:(1158,371), 124:(899,429), 430:(923,466), 431:(923,466),
    615:(1402,466),635:(1435,511),666:(1378,939),
    676:(950,267),677:(950,267),984:(938,458),985:(938,458),
    1037:(1026,645),1126:(950,538),1293:(985,606),1391:(960,540),
    1444:(1229,603),1724:(1072,678),1814:(819,497),1916:(1563,559),
    1992:(1010,675),2215:(1034,666),2216:(1034,666),
    2326:(640,492),2342:(1329,490),2371:(956,537),2403:(946,485),
    2404:(945,488),2405:(945,488),2412:(928,465),2542:(642,770),2645:(958,775),
}
def crop(im,center,w=372,h=190):
    x,y=center
    x=min(1920-w,max(0,int(x)-w//2))
    y=min(1080-h,max(0,int(y)-h//2))
    return np.ascontiguousarray(im[y:y+h,x:x+w])
def luma(x):
    return cv.transform(np.ascontiguousarray(x),np.array([[.2126,.7152,.0722]],'f4'))
def measure(src,rgb):
    a=luma(src);b=luma(rgb)
    e=cv.absdiff(a,b)
    hist=np.bincount(e.ravel(),minlength=256)
    n=e.shape[0]*e.shape[1];ranks=np.cumsum(hist)
    rank=lambda q:int(np.searchsorted(ranks,n*q))
    mse=cv.norm(a,b,cv.NORM_L2SQR)/n
    blur=cv.boxFilter(e,cv.CV_32F,(113,113))
    _,maxlocal,_,where=cv.minMaxLoc(blur)
    metrics=dict(mean=round(cv.mean(e)[0],4),p95=rank(.95),p99=rank(.99),p999=rank(.999),
                 maximum=int(e.max()),psnr=round(10.*math.log10(65025./max(1.e-9,mse)),3),
                 strongest_113px_mean=round(maxlocal,4),center=where)
    return metrics,cv.resize(a,(480,270),interpolation=cv.INTER_AREA),cv.resize(b,(480,270),interpolation=cv.INTER_AREA)
def pair(k,a,b,center):
    ca,cb=crop(a,center),crop(b,center)
    frame=Image.new('RGB',(754,216),(11,12,16));pen=ImageDraw.Draw(frame)
    frame.paste(Image.fromarray(ca),(3,2));frame.paste(Image.fromarray(cb),(379,2))
    pen.text((3,196),f'Absolute f{k}     ({center[0]}, {center[1]})',fill=(214,215,221))
    pen.text((379,196),f'Decoded f{k}',fill=(214,215,221))
    return frame
def pairs(folder,out,title):
    for i in range(0,len(out),8):
        batch=out[i:i+8]
        board=Image.new('RGB',(1508,216*((len(batch)+1)//2)),(11,12,16))
        for j,q in enumerate(batch):board.paste(q,((j%2)*754,(j//2)*216))
        board.save(folder/(title+f'-{i//8+1}.png'),compress_level=2)
def alignment(thumbs,frames):
    for k in sorted(frames):
        source,decoded=thumbs[k]
        values=[]
        for i in range(k-1,k+2):
            if i not in thumbs:continue
            neighbor=thumbs[i][0]
            m=cv.norm(source,neighbor,cv.NORM_L2SQR)/source.size
            e=cv.norm(decoded,neighbor,cv.NORM_L2SQR)/source.size
            values.append(dict(offset=i-k,movement=round(m,6),error=round(e,6)))
        frames[k]['nearby']=values
        if len(values)<2:continue
        matched=min(values,key=lambda v:v['error'])
        own=next(v['error'] for v in values if v['offset']==0)
        least=min(v['movement'] for v in values if v['offset']!=0)
        # Very slow holds can have less motion than one 8-bit display step.
        # PTS and decoded-frame checks still cover them, but there is little
        # independent visual evidence for a one-frame decision there.
        evidence='low motion' if least<.5 else 'registered'
        if matched['offset'] and least>=.5:
            evidence='review' if own-matched['error']>.25 else 'low separation'
        frames[k]['temporal']=evidence

def main(name,proof):
    stage=PATH/valid(name)
    receipt=json.loads((stage/'state.json').read_text('utf8'))
    lock,files=inputs()
    if receipt['render']!=lock:raise ValueError('The film differs from its production source')
    if file_hash(stage/'source.zip')!=receipt['archive']:raise ValueError('Altered source snapshot')
    verify(receipt['chunks'])
    movie=HERE/(name+'.mp4')
    if file_hash(movie)!=receipt['output']['sha256']:raise ValueError('Altered picture')
    clock=timing(movie)
    targets=[0]+[r['first'] for r in receipt['chunks'] if r['first']>0]+[LENGTH]
    targets=sorted(set(targets))
    frames=sorted(set([*WITNESSES,*(k for j in targets for k in range(j-3,j+3) if 0<=k<LENGTH)]))
    rows=[]
    for j in targets:
        start=max(0,min(LENGTH-6,j-3))
        rows.extend(range(start,start+6))
    # A rare slot boundary close to a chapter can overlap a second window.
    # Treat each six-frame row as its own strip in that case.
    strips=[Strip('joint-'+str(j),rows[6*i:6*i+6],248,6) for i,j in enumerate(targets)]
    frames=sorted(set(frames+rows))
    folder=HERE/proof
    folder.mkdir(exist_ok=True,parents=True)
    stats={};thumbs={};comparisons=[];stressed=[]
    film=Film(1920,4)
    for k,rgb in sample(movie,frames,1920):
        budget(HERE)
        src=film.frame(k/60.,7)
        data,ref,out=measure(src,rgb)
        stats[k]=dict(frame=k,**data)
        thumbs[k]=(ref,out)
        for strip in strips:strip.add(k,rgb)
        if k in WITNESSES:
            comparisons.append(pair(k,src,rgb,WITNESSES[k]))
        if k in targets or k==2645:stressed.append(pair(k,src,rgb,data['center']))
        if len(stats)%12==0:print('Compared',len(stats),'of',len(frames),report(HERE),flush=True)
    alignment(thumbs,stats)
    for i in range(0,len(strips),7):
        batch=strips[i:i+7]
        w,h=batch[0].sheet.size
        sheet=Image.new('RGB',(w,h*len(batch)),(12,13,16))
        for j,strip in enumerate(batch):sheet.paste(strip.sheet,(0,h*j))
        sheet.save(folder/f'joins-{1+i//7}.jpg',quality=97,subsampling=0)
    pairs(folder,comparisons,'native')
    pairs(folder,stressed,'stress')
    flags=[k for k,v in stats.items() if v.get('temporal')=='review']
    peaks=sorted(stats,key=lambda k:stats[k]['mean'],reverse=True)[:8]
    if inputs()[0]!=lock:raise ValueError('Inputs changed during verification')
    summary=dict(name=name,render=lock['hash'],output=receipt['output']['sha256'],clock=clock,
        joints=targets,compared=len(stats),largest_mae=peaks,inspect=flags,records=list(stats.values()))
    save(folder/'joints.json',summary)
    print('Joints',targets,'highest MAE',[(k,stats[k]['mean']) for k in peaks],
          'temporal leads',flags,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='master-a')
    p.add_argument('--proof',default='audit-master-a')
    a=p.parse_args()
    main(a.name,a.proof)

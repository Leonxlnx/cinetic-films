"""Compare decoded release pictures with independent renders at absolute frame times.

Read the film once in Rec. 709. At each edit, sample five adjacent source frames
and retain luma errors against both the intended position and its neighbors. This
distinguishes a one-frame slip from small compression differences on paper fibers.
"""
from pathlib import Path
import argparse,json,sys,subprocess
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from cut import Press,exposure,calendar_ui
from master import boundary,FPS,TAKES,hash_file
import numpy as np
import cv2 as cv
cv.setNumThreads(2)

# A chosen crop at each handoff, in native coordinates.
POINTS={
    0:(1020,643),boundary(6.):(968,527),boundary(12.):(1325,519),boundary(16.):(942,560),
    boundary(25.5):(843,825),boundary(29.):(897,288),boundary(32.):(1438,939),
    boundary(calendar_ui.LIFT):(1438,939),boundary(calendar_ui.OPEN):(550,543),
    boundary(38.):(978,265),boundary(40.31):(1089,580),1467:(195,540),boundary(42.68):(618,567),
    boundary(44.04):(961,533),boundary(46.):(682,516),1701:(765,537),boundary(52.):(1185,435),
    boundary(59.):(1003,465),boundary(60.):(1196,457),boundary(64.622):(778,849),
    boundary(69.):(548,382),2503:(1478,764),2565:(1694,670),2581:(1081,599),
    2611:(961,410),2675:(955,724),2849:(955,724)
}
assert set(TAKES[1:-1]).issubset(POINTS)

def decode(path,indices,first):
    expr='+'.join(f'eq(n\\,{n-first})' for n in indices)
    filt=f'select={expr},scale=in_color_matrix=bt709:out_range=full,format=rgb24'
    pipe=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(path),
        '-map','0:v:0','-an','-filter_threads','2','-vf',filt,'-fps_mode','passthrough',
        '-threads','1','-f','rawvideo','-'],stdout=subprocess.PIPE)
    try:
        for i in indices:
            raw=pipe.stdout.read(1920*1080*3)
            if len(raw)!=1920*1080*3:raise IOError(f'Unexpected frame size at {i}.')
            yield i,np.frombuffer(raw,'u1').reshape(1080,1920,3)
    finally:
        pipe.stdout.close()
        if pipe.wait():raise IOError('Decode failed.')

def luma(x):
    return cv.transform(x.astype('f4'),np.array([[.2126,.7152,.0722]],'f4'))

def check(ref,candidate):
    delta=cv.absdiff(ref,candidate)
    avg,sd=(float(z[0,0]) for z in cv.meanStdDev(delta))
    mse=avg**2+sd**2
    return dict(luma_mae=round(avg,4),luma_psnr_db=round(float(10.*np.log10(65025./max(1.e-12,mse))),3),
                percent_over_8=round(float((delta>8.).mean()*100),3))

def neighbor(a,b,v):
    # Compare only pixels affected by the timing difference.
    active=cv.absdiff(a,b)>5.
    count=int(active.sum())
    if count<1000:return dict(active=count)
    expected=np.abs(v-a)[active]
    alternative=np.abs(v-b)[active]
    return dict(active=count,chosen_error=round(float(expected.mean()),3),
                neighbor_error=round(float(alternative.mean()),3))

def write_compare(folder,i,original,film,point):
    x,y=point
    crop=np.s_[y-108:y+108,x-192:x+192]
    raw=original[crop]
    test=film[crop]
    heat=cv.applyColorMap(np.clip(cv.absdiff(luma(raw),luma(test))*17.,0,255).astype('u1'),cv.COLORMAP_INFERNO)
    header=cv.resize(film,(384,216),interpolation=cv.INTER_AREA)
    tiles=(header[:,:,::-1],raw[:,:,::-1],test[:,:,::-1],heat)
    labels=(f'Frame {i}    {i/FPS:.3f}s','Source     1 to 1','Decoded     1 to 1','Luma error     x17')
    out=np.full((248,4*388+4,3),23,'u1')
    for j,(tile,name) in enumerate(zip(tiles,labels)):
        left=j*388+4
        out[4:220,left:left+384]=tile
        cv.putText(out,name,(left+6,239),cv.FONT_HERSHEY_SIMPLEX,.46,(207,202,199),1,cv.LINE_AA)
    cv.imwrite(str(folder/f'pair-{i:05d}.png'),out)

def compare(path,folder,first=0,count=2850,only=None,radius=2):
    folder.mkdir(exist_ok=True,parents=True)
    desired=only or list(POINTS)
    indexes=sorted({n+j for n in desired for j in range(-radius,radius+1) if first<=n+j<first+count})
    if not indexes:raise ValueError('No requested frame falls within this clip.')
    stats=[];suspects=[];previous=None;poster_check=None
    press=Press(1920,True)
    try:
        for i,decoded in decode(path,indexes,first):
            guard.budget(D)
            source=exposure(press,i/FPS,FPS,0)
            a,b=luma(source),luma(decoded)
            item=dict(frame=i,**check(a,b))
            if previous and previous[0]==i-1:
                _,p,q=previous
                item['vs_previous']=neighbor(a,p,b)
                stats[-1]['vs_next']=neighbor(p,a,q)
            if i in desired:
                write_compare(folder,i,source,decoded,POINTS.get(i,(960,540)))
                print(i,item['luma_mae'],'MAE',flush=True)
            if i==1701 and path.name=='final.mp4' and (D/'poster.jpg').exists():
                proof=cv.imread(str(D/'poster.jpg'))[:,:,::-1]
                poster_check=check(b,luma(proof))
            stats.append(item);previous=(i,a,b)
    finally:press.release()
    for item in stats:
        for side in ('vs_previous','vs_next'):
            test=item.get(side,{})
            if 'neighbor_error' in test and test['chosen_error']>test['neighbor_error']+.5:
                suspects.append([item['frame'],side])
    report=dict(file=path.name,sha256=hash_file(path),sampled_frames=len(stats),neighbors_to_inspect=suspects,
        highest_luma_mae=max(x['luma_mae'] for x in stats),lowest_luma_psnr_db=min(x['luma_psnr_db'] for x in stats),
        poster_vs_decoded=poster_check)
    print(report,flush=True)
    (folder/'continuity.json').write_text(json.dumps(dict(**report,pictures=stats),indent=2),'utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--film',default='final.mp4')
    p.add_argument('--out',default='prev/review/continuity')
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--count',type=int,default=2850)
    p.add_argument('--only',type=int,nargs='+')
    p.add_argument('--radius',type=int,default=2)
    a=p.parse_args()
    compare(D/a.film,D/a.out,a.first,a.count,a.only,a.radius)

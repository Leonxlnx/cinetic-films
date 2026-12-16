"""Reproduce the original shutter on both sides of each section boundary.
Compare reference luminance with the decoded picture and with its neighbour.
"""
from finish import ROOT,V,NAMES,FRAMES_AT,FRAMES,FPS,TEMPORAL,guard,write_json
from inspection import metadata,decode,bar,save
from render import draw,BEAT
from fast import Fast
import argparse,cv2 as cv,numpy as np
from math import log10
def exposure(k):
    j=np.searchsorted(FRAMES_AT,k,side='right')-1
    name=NAMES[j]
    b=k/FPS/BEAT
    moving=b<24.4 or 25.8<=b<39. or 46.<b<86. or 88.85<b<91.8
    n=TEMPORAL[name]
    return name,n if moving else max(1,n//2)
def y_prime(image):
    return cv.transform(image,np.array([[[.2126,.7152,.0722]]],dtype='float32').reshape(1,3)).astype('float32')
def error(ideal,actual):
    delta=np.abs(ideal-actual)
    mse=np.mean(delta**2)
    return dict(mae=round(float(delta.mean()),4),p95=round(float(np.percentile(delta,95)),2),
                psnr_db=round(10.*log10(255.**2/max(.00001,mse)),2))
def verify(video):
    if metadata(video)!=(1920,1080,FRAMES):raise ValueError('Use the native movie')
    guard.budget(ROOT)
    engine=Fast(1920,quality=2,variant=7)
    values=[];stems=[]
    for left,right in [(0,2),*( (v-1,v+1) for v in FRAMES_AT[1:-1] ),(FRAMES-2,FRAMES)]:
        row=[];a=[];d=[];entries=[]
        for k,rgb in decode(video,left,right):
            guard.budget(ROOT)
            name,count=exposure(k)
            original=draw(engine,None,k,count,152.,60)
            reference=y_prime(original)
            actual=y_prime(rgb)
            a.append(reference);d.append(actual)
            record=error(reference,actual)
            record.update(frame=k,section=name,shutter_samples=count)
            entries.append(record)
            print(k,name,count,record['psnr_db'],'dB',flush=True)
            small=cv.resize(rgb,(320,180),interpolation=cv.INTER_AREA)
            heat=cv.resize(np.abs(reference-actual),(320,180),interpolation=cv.INTER_AREA)
            heat=cv.applyColorMap(np.uint8(np.clip(heat*22.,0.,255.)),cv.COLORMAP_INFERNO)[:,:,::-1]
            row.extend((np.vstack([bar(320,'Decoded   '+str(k)),small]),np.vstack([bar(320,'Luma difference   x22'),heat])))
        for i in [0,1]:
            entries[i]['neighbor_psnr_db']=error(a[1-i],d[i])['psnr_db']
            entries[i]['preferred_source_frame']=left+(i if entries[i]['psnr_db']>=entries[i]['neighbor_psnr_db'] else 1-i)
        values.extend(entries)
        stems.append(np.hstack(row))
    write_json(V/(video.stem+'-seams.json'),dict(method='Independent absolute-time shutter versus decoded release. Y prime at full range.',frames=values))
    save(np.vstack(stems),V/(video.stem+'-seams.png'))
    print('Minimum luma PSNR',min(v['psnr_db'] for v in values),'dB. Closer-neighbor flags',
          [v['frame'] for v in values if v['preferred_source_frame']!=v['frame']],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    verify(ROOT/p.parse_args().source)

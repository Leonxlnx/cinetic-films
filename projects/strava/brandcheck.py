"""Read the actual release lockup through the 709 matrix and match the original SVG."""
from inspection import decode,save,V,ROOT,np,cv,bar,json,argparse,budget,metadata
from render import clock_time,BEAT
from art import paper,logo,g,W,O,rgba
import hashlib
def target(k):
    b=clock_time(k)[0]/BEAT
    s=g.arrival(b,90.,91.86,3.8)
    return g.mix(621.,872.,s)*(1.+.014*g.step(b,91.74,98.))
def mask(k):
    surface,c=paper(1000,244,1.,None)
    logo(c,500.,122.,target(k),W)
    return rgba(surface)[:,:,3].copy()>127
def measure(im,k):
    obj=im[418:662,460:1460]
    hot=mask(k)
    bright=obj[:,:,2]>127
    inter=np.count_nonzero(hot&bright)
    union=np.count_nonzero(hot|bright)
    iou=round(float(inter/max(union,1)),6)
    y,x=np.nonzero(bright)
    bbox=[int(x.min()+460),int(y.min()+418),int(x.max()+460),int(y.max()+418)] if len(x) else []
    close=cv.erode(hot.astype('uint8'),np.ones((7,7),'uint8'))>0
    white=np.median(obj[close],axis=0).astype('int32').tolist()
    orange=np.median(im[160:260,190:290],axis=(0,1)).astype('int32').tolist()
    return dict(frame=k,expected_width=round(float(target(k)),4),ink_bounds=bbox,white=white,orange=orange,intersection_over_union=iou)
def assess(path,origin=0):
    if metadata(path)[:2]!=(1920,1080):raise ValueError('Use the native movie')
    frames=(2455,2457,2461,2466,2476,2491,2515,2577,2672)
    rows=[];tiles=[];scan=[]
    previous=None
    for j,image in decode(path,2455-origin,2673-origin):
        k=j+origin
        budget(ROOT)
        record=measure(image,k)
        crop=image[418:662,460:1460]
        if previous is not None:record['mean_change']=round(float(cv.absdiff(crop,previous).mean()),5)
        previous=crop.copy()
        rows.append(record)
        scan.append(crop[124,786:956,2])
        if k in frames:
            small=cv.resize(image,(368,207),interpolation=cv.INTER_AREA)
            tiles.append(np.vstack([bar(368,'Frame  '+str(k)),small]))
    line=cv.resize(np.array(scan),(1104,198),interpolation=cv.INTER_LINEAR)
    save(np.vstack([*[np.hstack(tiles[i:i+3]) for i in range(0,9,3)],
                    bar(1104,'Right edge of the mark across the hold'),np.repeat(line[:,:,None],3,axis=2)]),V/(path.stem+'-brand.png'))
    minscore=min(rows,key=lambda r:r['intersection_over_union'])
    latest=rows[-1]
    result=dict(minimum_match=minscore,last_frame=latest,target_orange=list(g.rgb(O)),
                source_sha256=hashlib.sha256((ROOT/'assets'/'logo.svg').read_bytes()).hexdigest(),
                exact_repeats=[r['frame'] for r in rows if r.get('mean_change')==0.],frames=rows)
    (V/(path.stem+'-brand.json')).write_text(json.dumps(result,indent=2),'utf8')
    print('Minimum shape agreement',minscore['intersection_over_union'],'final orange',latest['orange'],
          'white',latest['white'],'exact repeats',len(result['exact_repeats']),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    p.add_argument('--origin',type=int,default=0)
    options=p.parse_args()
    assess(ROOT/options.source,options.origin)

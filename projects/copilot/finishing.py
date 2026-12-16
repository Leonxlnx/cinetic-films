"""Calibrate the master shutter on moving edges and check the final letter shapes.

These are quality measurements on the approved camera. No optical-flow
interpolation or written-back film frames. The dense reference uses ordinary
subframe samples with the actual changing material and a full precision sum.
"""
from film import *
from masterplan import inputs,valid,save
from viewport import Gate
from reader import Reader
from guard import report
import hashlib,gc,argparse

# Trial subframe counts. Every entry comes from a crest of the recorded
# vertex velocity or from a small critical letter during motion.
FAST=[
    (35,36,96),(737,28,88),(1617,78,180),(1618,78,192),(724,28,92),
    (1600,38,86),(931,18,62),(889,18,62),(1174,18,56),(1584,22,68),
    (11,8,36),(24,30,76),(45,24,80),(65,20,60),(92,14,54),
    (248,12,52),(264,16,56),(326,14,54),(363,11,45),(476,8,42),
    (509,10,46),(581,10,45),(715,30,92),(815,15,62),(901,15,52),
    (945,21,65),(1021,11,48),(1123,20,55),(1227,20,55),(1348,12,45),
    (1499,22,64),(1599,39,86),(1608,24,90),(1613,40,118),(1615,68,168),
    (1619,56,168),(1621,34,106),(1679,14,54),(1880,10,44),(2134,9,38),
    (2235,12,54),(2320,11,42),
]
NEEDED=[0,13,35,185,286,375,391,401,426,611,634,672,841,859,893,
  898,900,901,905,908,914,918,922,923,924,925,926,927,928,930,931,934,941,983,
  1006,1011,1161,1318,1325,1351,1368,1398,1440,1450,1486,1517,1548,1549,
  1551,1557,1558,1562,1566,1571,1580,1592,1598,1603,2047,2264,2364,2388,2477,2607,2615]
PICKS=[13,185,924,925,1006,1161,1351,1398,1450,1548,1592,2047,2477]

def native(camera,k,n):
    return camera.lens.output(camera.expose,k/60.,n,span=shutter(k))

def quality(a,b):
    # Compare in code values, then compare local contrast errors
    # after resizing to the gallery's compact playback viewport.
    d=cv.absdiff(a,b)
    peak=np.max(d,axis=2)
    d2=cv.absdiff(*[cv.resize(x,(390,219),interpolation=cv.INTER_AREA) for x in (a,b)])
    return dict(mae=round(float(d.mean()),4),peak=int(peak.max()),
                over3=int((peak>3).sum()),over8=int((peak>8).sum()),over16=int((peak>16).sum()),
                q999=round(float(np.quantile(peak,.999)),3),
                compact=round(float(d2.mean()),4),compact_peak=int(d2.max()),
                compact_over4=int((d2.max(2)>4).sum()))
def crop(a,b,w,h):
    # Native comparison window with greatest total difference.
    delta=cv.absdiff(a,b).max(axis=2)
    low=cv.resize(delta,(240,135),interpolation=cv.INTER_AREA)
    weights=cv.boxFilter(low.astype('f4'),-1,(w//8,h//8),borderType=cv.BORDER_CONSTANT)
    y,x=np.unravel_index(weights.argmax(),weights.shape)
    return max(0,min(int(x)*8-w//2,1920-w)),max(0,min(int(y)*8-h//2,1080-h))

def strip(rows,dest):
    w,h=408,243
    canvas=Image.new('RGB',(3*(w+4),len(rows)*(h+18)),(12,17,26))
    pen=ImageDraw.Draw(canvas)
    for i,(k,x,y,parts) in enumerate(rows):
        for j,(count,pixels) in enumerate(parts):
            origin=(w+4)*j,(h+18)*i
            canvas.paste(Image.fromarray(pixels),origin)
            pen.text((origin[0]+3,origin[1]+h),f'{k}   x{x}  y{y}   {count} exposures',(177,198,217))
    canvas.save(dest,compress_level=2)

def test(folder,begin,limit):
    folder.mkdir(exist_ok=True,parents=True)
    cam=Film(1920,2.)
    gate=Gate(width=390,heavy=False)
    reading=Reader()
    ident=inputs()[0]['hash']
    destination=folder/'plates'
    destination.mkdir(exist_ok=True,parents=True)
    records=[]
    for k in NEEDED:
        if time.monotonic()-begin>limit:break
        budget(ROOT)
        orig=cam.frame(k,6)
        records.append(dict(frame=k,hash=hashlib.sha256(orig).hexdigest()))
        gate.feed(k,orig)
        reading.feed(k,orig)
        if k in PICKS:
            Image.fromarray(orig).save(destination/(str(k)+'.png'),compress_level=1)
    gate.save(folder/'view')
    reading.finish(folder/'readback')
    save(folder/'tested.json',dict(used=ident,plates=records))
    del gate,reading
    gc.collect()
    print('Typography and overview',time.monotonic()-begin,report(ROOT),flush=True)

    rows=[]
    records=[]
    lens=cam.lens
    fixed=lens.sum
    col=lens.ctx.texture(lens.size,4,dtype='f4')
    col.repeat_x=col.repeat_y=False
    precise=lens.ctx.framebuffer([col])
    for i,(k,sample,reference) in enumerate(FAST):
        if time.monotonic()-begin>limit:break
        budget(ROOT)
        base=time.monotonic()
        old=base_samples(k,6)
        lens.sum=fixed
        lens.dense_sum=fixed
        a=native(cam,k,old)
        if k in (35,1617,1600,65,737,2235):
            f=native(cam,k,sample)
        else:f=None
        lens.sum=precise
        lens.dense_sum=precise
        b=native(cam,k,sample)
        c=native(cam,k,reference)
        cost=time.monotonic()-base
        row=dict(frame=k,original=old,proposed=sample,reference=reference,seconds=round(cost,3),
            old=quality(a,c),trial=quality(b,c))
        if f is not None:row.update(storage=quality(f,b))
        records.append(row)
        print(k,'cost',round(cost,2),'pixels >8',row['old']['over8'],row['trial']['over8'],
              'at 390',row['old']['compact_over4'],row['trial']['compact_over4'],flush=True)
        if i%4==0:print(report(ROOT),flush=True)
        x,y=crop(a,c,408,243)
        parts=[(n,image[y:y+243,x:x+408].copy()) for n,image in [(old,a),(sample,b),(reference,c)]]
        rows.append((k,x,y,parts))
        if len(rows)>=4 or i==len(FAST)-1:
            strip(rows,folder/f'sample-{i//4}.png')
            rows=[]
        if i%4==3:save(folder/'sampling.json',records)
    lens.sum=fixed
    lens.dense_sum=None
    precise.release()
    col.release()
    save(folder/'sampling.json',records)
    print('Calibrated',len(records),'of',len(FAST),round(time.monotonic()-begin,2),report(ROOT),flush=True)
    if inputs()[0]['hash']!=ident:raise ValueError('Production inputs changed during tests.')
    return records

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--tag',default='precision')
    args.add_argument('--seconds',type=int,default=173)
    opts=args.parse_args()
    folder=ROOT/'research'/valid(opts.tag)
    folder.mkdir(exist_ok=True,parents=True)
    test(folder,time.monotonic(),opts.seconds)

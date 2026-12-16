"""Follow the red and green contours as the backlight goes out.

These relative measurements compare moving treatments of the same words.
They are local image statistics, not an accessibility or readability grade.
Mobile pixels come from the actual MP4 decoder. The foreground mask is
regenerated from the upright text and its articulation in duet.glsl.
"""
from pathlib import Path
import sys,json,math
sys.path.insert(0,str(Path(__file__).parents[1]))
import retina
from reply import *
W,H=retina.W,retina.H
def comp(f,k):
    t=beat(f)
    lean=ease(t,41.47,43.159)
    scale=1.+.135*sin(pi*lean)
    hit=41.719+k*.553
    spin=ease(t,41.779+k*.242,43.071+k*.161)
    contact=exp(-((t-hit-.074)/.249)**2)*soft(t,hit-.027,hit+.155)
    oldx=(RED,GREEN)[k]-960.
    oldy=936.-SCROLL-540.+lean*151.
    dest=[(-264.,-218.),(151.,186.)][k]
    spring=sin(pi*spin)
    z=mix(RZ/WORD_MASK_SIZE,(5.56,4.83)[k],spin)*(1.+.18*contact+.125*spring)
    angle=(-.228,.213)[k]*spring
    x=mix(oldx*scale,dest[0],spin)
    y=mix(oldy*scale,dest[1],spin)-spring*(74.,-113.)[k]
    return (960.+x,540.+y,z,angle)
def mask(f,k):
    x,y,z,angle=comp(f,k)
    p,c=ui.page(1920,1080,2.*W/1920.,0)
    c.translate(x,y)
    c.rotate(math.degrees(angle))
    c.scale(z,z)
    label(c,('Red','green')[k],0.,0.,WORD_MASK_SIZE,0xffffff,643,-.006,.5,base=.341)
    return cv.resize(ui.result(p)[:,:,0],(W,H),interpolation=cv.INTER_AREA)
def oklab(rgb):
    u=rgb.astype('f')/255.
    u=np.where(u<=.04045,u/12.92,((u+.055)/1.055)**2.4)
    roots=np.cbrt(u@np.float32([[.41222,.53633,.05145],[.21190,.68070,.10740],[.08830,.28172,.62998]]).T)
    return roots@np.float32([[.21045,.79362,-.00407],[1.97799,-2.42859,.45060],[.02590,.78277,-.80868]]).T
def measure(pic,f):
    masks=[mask(f,i) for i in range(2)]
    surround=cv.dilate(np.uint8(np.maximum(*masks)>20),np.ones((5,5),'u1'))
    dist,labels=cv.distanceTransformWithLabels(surround,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
    samples=pic[surround==0]
    rows=[]
    for i,area in enumerate(masks):
        core=(area>209)&(masks[1-i]<60)
        lit=pic[core][:,::-1]
        local=samples[labels[core]-1][:,::-1]
        delta=oklab(lit)-oklab(local)
        contrast=np.linalg.norm(delta,axis=1)
        low=float(np.mean(contrast<.138))
        data=np.percentile(contrast,(5,25,50))
        rows.append(dict(frame=f,word=('Red','green')[i],count=int(core.sum()),beat=round(beat(f),4),
                         low=round(low,4),p05=round(float(data[0]),4),p25=round(float(data[1]),4),p50=round(float(data[2]),4)))
    return rows
def audit(file):
    root=C/'read'
    root.mkdir(exist_ok=True)
    records=[];shots={}
    for f,pic in retina.frames(file,frame(41.38),frame(42.89)):
        records.extend(measure(pic,f))
        shots[f]=pic.copy()
    picks=set()
    for i in (0,1):
        rows=records[i::2]
        order=sorted(rows,key=lambda a:a['p25'])
        print(file.name,i,'weakest transition samples',[(r['frame'],r['p25'],r['p50'],r['low']) for r in order[:4]],flush=True)
        for r in order[:2]:
            for delta in (-1,0,1):
                if r['frame']+delta in shots:picks.add(r['frame']+delta)
    for k in (41.51,41.719,41.88,42.03,42.272,42.53,42.689):picks.add(frame(k))
    pictures=[shots[f] for f in sorted(picks)]
    while len(pictures)%3:pictures.append(np.zeros_like(pictures[0]))
    cv.imwrite(str(root/(file.stem+'.png')),np.vstack([np.hstack(pictures[i:i+3]) for i in range(0,len(pictures),3)]))
    (root/(file.stem+'.json')).write_text(json.dumps(dict(metrics=records,board=sorted(picks)),indent=2),encoding='utf-8')
if __name__=='__main__':audit(ROOT/sys.argv[1])

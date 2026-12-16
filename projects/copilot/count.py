"""Count the real strips in the small decoded image at the three printed states.

Sample one continuous section through each row of paper. The section follows
the projected local mid-height of the physical surfaces. Its path comes from
the vertex shader. Detection itself uses the decoded image at player width.
"""
from tracking import Camera,projected
from device import *
from masterplan import save
import gc

STATIONS={
    112:(6,6),124:(6,6),543:(12,6),624:(12,6),
    1718:(12,12),1779:(12,12),1880:(12,12),1898:(12,12),2047:(12,12)}
WIDTHS=(320,390)
HEIGHTS=(3,6,9,12,15)
MOMENTS={112:'initial',124:'initial',543:'one side',624:'question',1718:'both sides',1779:'both sides',
         1880:'turning',1898:'turning',2047:'fully open'}
# Fixed exposure times through each count, followed by turns into or out
# of a pose. These repeat the test on the decoded master, every sixth frame.
HOLD_TIMES=[
    ('six on each side',100,148,(6,6)),
    ('only the green changed',536,620,(12,6)),
    ('both rows corrected',1718,1844,(12,12)),
    ('the open artwork',1975,2107,(12,12))]
HOLDS={k:target for title,start,stop,target in HOLD_TIMES for k in range(start,stop,6)}

def sections(xy,count,slice_=9):
    # Return one ordered polyline per physical face. Until the split,
    # even and odd mesh instances are two parts of one physical strip.
    parts=[]
    group=12//count
    for start in range(0,12,group):
        curve=xy[start:start+group,:,:,slice_,:].reshape(-1,2)
        parts.append(curve)
    return parts

def line(points):
    delta=np.linalg.norm(np.diff(points,axis=0),axis=-1)
    ticks=np.r_[0.,np.cumsum(delta)]
    samples=np.linspace(0.,ticks[-1],max(3,round(ticks[-1]*8.)))
    return np.stack([np.interp(samples,ticks,q) for q in points.T],axis=-1)

def detect(img,paths):
    # The upper row is green and the lower iris. Both have a strong
    # channel even in the folded return. Slots are graphite with a peak
    # of 16. Test three thresholds against the actual sampled pixels.
    h,w=img.shape[:2]
    lanes=[]
    scaled=[p*[w/1920.,h/1080.]-.5 for p in paths]
    margin=float('inf')
    for i,curve in enumerate(scaled):
        if i:
            lane=np.stack([scaled[i-1][-1],curve[0]])
            lanes.append(line(lane))
        lanes.append(line(curve))
        margin=min(margin,float(curve.min()),float(((w-1.,h-1.)-curve).min()))
    pts=np.concatenate(lanes)
    px=cv.remap(img,pts.reshape(1,-1,2).astype('f4'),None,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)[0]
    level=px.max(axis=1).astype('f4')
    lengths=np.r_[0,np.cumsum(list(map(len,lanes)))]
    # Count rising levels on the complete polyline without using mesh
    # divisions to force a desired number. A short flash under one pixel
    # wide cannot count as a face in a small player.
    counts=[]
    for threshold in (38,54,70):
        lit=(level>=threshold).astype(int)
        delta=np.diff(np.r_[0,lit,0])
        runs=np.flatnonzero(delta==-1)-np.flatnonzero(delta==1)
        counts.append(int(sum(runs>=8)))
    paper=[];slots=[]
    for i,(l,r) in enumerate(zip(lengths,lengths[1:])):
        data=level[l:r]
        if i%2:slots.append(float(data.min()))
        else:paper.append(float(data.max()))
    return dict(width=w,readings=counts,tightest_dark=max(slots),lowest_ink=min(paper),
                margin=round(margin,2),backgrounds=slots,paper=paper),pts,px

def trace(with_motion=False):
    camera=Camera()
    data={}
    frames=STATIONS|HOLDS if with_motion else STATIONS
    for k,(u,v) in frames.items():
        budget(ROOT)
        raw=camera.sample(k)
        xy,mask=projected(raw)
        data[k]=[[(sections(piece,number,j)) for j in HEIGHTS]
                 for piece,number in ((xy[:12],u),(xy[12:],v))]
    del camera
    gc.collect()
    return data

def intervals(photos,data):
    """Keep the original midpoint and threshold fixed for the time sample."""
    report=[]
    for title,first,end,target in HOLD_TIMES:
        for w in WIDTHS:
            samples=[]
            runs=[]
            for k in range(first,end,6):
                counts=[]
                for levels in data[k]:
                    measurement,_,_=detect(photos[k,w],levels[HEIGHTS.index(9)])
                    counts.append(measurement['readings'][1])
                match=counts==list(target)
                if match:
                    if runs and runs[-1][-1]==k-6:runs[-1].append(k)
                    else:runs.append([k])
                samples.append(dict(frame=k,observed=counts,match=match))
            longest=max(runs,key=len,default=[])
            report.append(dict(label=title,width=w,expected=target,samples=samples,
                        best_sequence=longest,
                        span_sec=round((longest[-1]-longest[0])/60.,3) if longest else 0.))
            print('Reading interval',title,w,len(longest),'of',len(samples),flush=True)
    return report

class Separation:
    def __init__(self,with_motion=False):
        self.photos={}
        self.motion=with_motion
    def feed(self,k,pic):
        if k not in STATIONS and (not self.motion or k not in HOLDS):return
        for w in WIDTHS:
            self.photos[k,w]=cv.resize(pic,(w,round(w*9/16)),interpolation=cv.INTER_AREA)
    def write(self,folder,frames=None):
        data=trace(self.motion)
        if frames is None:frames=list(STATIONS)
        sheets=Image.new('RGB',(3*400,ceil(len(frames)/3)*336),(10,15,22))
        pen=ImageDraw.Draw(sheets)
        rows=[]
        for i,k in enumerate(frames):
            x=(i%3)*400;y=(i//3)*336
            for w in WIDTHS:
                pic=self.photos[k,w]
                if w==390:sheets.paste(Image.fromarray(pic),(x,y))
                for j,levels in enumerate(data[k]):
                    # Preserve the single midpoint read. Independently sample
                    # closer to the crease and closer to the open edges to
                    # distinguish a foreshortened gap from a missing strip.
                    independent=[]
                    for yindex,paths in zip(HEIGHTS,levels):
                        measured,where,px=detect(pic,paths)
                        if yindex==9:row,points,ink=measured,where,px
                        independent.append(measured['readings'])
                    row['across_height']=independent
                    row.update(frame=k,layer=('green','iris')[j],expected=STATIONS[k][j],moment=MOMENTS[k])
                    row['middle_agrees']=row['readings'][1]==row['expected']
                    rows.append(row)
                    if w==390:
                        pos=y+222+j*38
                        strip=Image.fromarray(np.ascontiguousarray(ink[None,:,:]))
                        strip=strip.resize((390,21),Image.Resampling.BOX)
                        sheets.paste(strip,(x,pos))
                        pen.text((x+3,pos+21),f"{row['layer']}   {row['readings']}   expected {row['expected']}",(169,194,225))
            pen.text((x+3,y+305),f'Frame {k}    {MOMENTS[k]}',(183,200,226))
        folder.mkdir(exist_ok=True,parents=True)
        sheets.save(folder/'sections.png',compress_level=2)
        values=dict(description='Physical midpoint of each paper row independently projected on the small decoded frame. Count uninterrupted bright runs of at least one pixel along the entire section.',
            thresholds=[38,54,70],target_widths=WIDTHS,readings=rows,
            across_height='The same three thresholds at each listed height from the shared crease to the outer edge. No result substitutes for the midpoint.',
            heights=[f'{j}/18' for j in HEIGHTS])
        if self.motion:
            values['motion_note']='Every sixth frame with fixed threshold 54 at mid-height. The interval is first to last matching sample. There is no estimate between samples.'
            values['motion']=intervals(self.photos,data)
        save(folder/'sections.json',values)
        print('Strip count checks',sum(v['middle_agrees'] for v in rows),'of',len(rows),flush=True)
        return values

if __name__=='__main__':
    check=Separation()
    frames=[1880,2047]
    for k in frames:
        p=ROOT/f'research/preflight/plates/{k}.png'
        check.feed(k,np.asarray(Image.open(p)))
    values=check.write(ROOT/'research/precision',frames)
    for row in values['readings']:print(row['frame'],row['layer'],row['width'],row['readings'],row['tightest_dark'],row['lowest_ink'])

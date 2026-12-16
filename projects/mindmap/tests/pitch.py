"""Follow the two vertical strokes in the decoded picture and compare their notes.

At the beginning we measure the separation of the two colored copies along
the measured long axis of each stroke. Dividing by the stroke length removes
the changing scale. At the end we measure the red or green stop inside two
small windows which remain on the bright surfaces as each stem rotates.
All estimates here are optical. Exact sample times belong to the score.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from space import *
import master,retina
INTRO=(41,91)
RETURN=(2315,2358)

def split(pic):
    h,w=pic.shape[:2]
    lit=np.uint8(np.maximum(pic[:,:,1],pic[:,:,2])>108)
    outlines=cv.findContours(lit,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)[0]
    upright=[]
    for path in outlines:
        x,y,a,b=cv.boundingRect(path)
        center=(x+.5*a)/w
        if not (.342<center<.552 and b>.275*h and b>1.92*a):continue
        contour=path.reshape(-1,2)-[x,y]
        use=np.zeros((b,a),'u1')
        cv.drawContours(use,[contour.astype('i4')],-1,1,-1)
        yy,xx=np.nonzero(use)
        coords=np.stack((xx,yy),axis=0).astype('d')
        vals,vecs=np.linalg.eigh(np.cov(coords))
        axis=vecs[:,-1];axis*=np.sign(axis[1])
        along=axis@coords
        measures=[]
        for channel in (2,1):
            keep=pic[yy+y,xx+x,channel]>108
            band=along[keep]
            p,q=np.percentile(band,[.5,99.5])
            measures.append((float(band.mean()),float(q-p)))
        (r,dr),(g,dg)=measures
        upright.append(dict(x=round(float(center),4),offset=round(g-r,3),length=round(.5*(dr+dg),3),
                            separation=round(2.*(g-r)/(dr+dg),6)))
    return sorted(upright,key=lambda row:row['x'])
def dye(pic):
    h,w=pic.shape[:2]
    readings=[]
    for color,x,y,channel in [('red',-184,-110,1),('green',-4,0,2)]:
        def px(x):return round((960.+x)*w/1920.)
        def py(y):return round((540.+y)*h/1080.)
        area=pic[py(y-13):py(y+13),px(x-13):px(x+13)]
        cover=np.mean(np.maximum(area[:,:,1],area[:,:,2])>128)
        readings.append(dict(color=color,coverage=round(float(cover),4),
                             dropped_channel=round(float(np.median(area[:,:,channel])),3)))
    return readings
def maximum(rows):
    f=max(rows,key=rows.get)
    a=rows.get(f-1);b=rows[f];c=rows.get(f+1)
    if a is None or c is None or abs(a+c-2*b)<1.e-7:return f
    return f+.5*(a-c)/(a+c-2*b)
def crossing(rows,level):
    for f,v in rows.items():
        before=rows.get(f-1)
        if before is not None and before<level<=v:return f-1.+(level-before)/(v-before)
def compare(screen,folder,*,fit=False,review=False):
    score=master.read(folder/'score.json')
    events=[event for event in score['events'] if event['name'] in ('first l','second l') or
            event['name'] in ('red','green') and event['frame']<100]
    assert len(events)==4
    first={};second={};data=[];rows=[]
    checked={}
    if not fit and not review and (folder/'matches.json').is_file():
        checked={(r['frame'],r['action']):r for r in master.read(folder/'matches.json')}
    def stream(bounds):
        if not fit:return retina.frames(screen,*bounds,native=True)
        from master_sample import FRONT,INSPECT
        a,b=bounds
        skip=0 if a==INTRO[0] else FRONT+len(INSPECT)-a
        return ((i-skip,pic) for i,pic in retina.frames(screen,a+skip,b+skip,native=True))
    for f,pic in stream(INTRO):
        values=split(pic)
        if len(values)==2:first[f]=values
        if f in (50,55,60,72,77,82):
            rows.append(cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)[:,108:239])
    rows.append(None)
    for f,pic in stream(RETURN):
        second[f]=dye(pic)
        if f in (2322,2327,2332,2342,2347,2352):
            rows.append(cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)[:,108:239])
    for i,cue in enumerate(events):
        center=cue['sample']/800.
        strike=cue['peak_sample']/800.
        record=dict(name=cue['name'],onset_frame=center,audio_peak_frame=strike)
        evidence=checked.get((cue['frame'],cue['name']))
        if evidence is not None:
            record['dry_in_aac']=evidence
        def delta(f):
            return dict(frame=round(f,4),from_onset_ms=round((f-center)*1000./60.,4),
                        from_audio_peak_ms=round((f-strike)*1000./60.,4))
        if i<2:
            values={f:v[i]['separation'] for f,v in first.items() if abs(f-center)<12}
            record['frames_tracked']=len(values)
            if values:
                peak=maximum(values)
                record['separation']=round(max(values.values()),4)
                record['optical_apex']=delta(peak)
        else:
            samples={f:v[i-2] for f,v in second.items() if abs(f-center)<11.95 and v[i-2]['coverage']>.96}
            record['frames_tracked']=len(samples)
            if len(samples)>12:
                low=np.median([q['dropped_channel'] for q in list(samples.values())[-4:]])
                high=np.median([q['dropped_channel'] for q in list(samples.values())[:3]])
                values={f:(high-r['dropped_channel'])/(high-low) for f,r in samples.items()}
                record['coverage_at_attack']=round(float(np.interp(center,list(values),list(values.values()))),4)
                for k,threshold in (('half',.5),('eighty',.8),('full',.95)):
                    f=crossing(values,threshold)
                    if f is not None:record[k]=delta(f)
        data.append(record)
        print('Two strokes',record,flush=True)
    label='pitch-review' if review else 'pitch-draft' if fit else 'pitch-print'
    master.write(folder/(label+'.json'),dict(screen=screen.name,events=data,opening=first,closing=second))
    board=np.vstack([np.hstack(rows[:6]),np.hstack(rows[7:])])
    cv.imwrite(str(folder/(label+'.png')),board)
    return data

if __name__=='__main__':
    folder=C/'master'
    if '--fit' in sys.argv:compare(C/'fit/first.mp4',folder,fit=True)
    elif '--review' in sys.argv:compare(C/'preview.mp4',folder,review=True)
    else:compare(ROOT/'final.mp4',folder)


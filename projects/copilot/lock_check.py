"""Final camera and compact read-through on the master settings, without encoding."""
from masterplan import *
from lineage import inspect,compare_first,CORRECTIONS
from viewport import board
from count import STATIONS,Separation
from palette_check import Palette,FRAMES as COLORS
from reader import Reader,CHOSEN
from guard import report
from film import Film,time_samples
import gc

PATHS=(35,737,1617,1618)
RANDOM=(13,925,1161,1174,1398,1548,1592,1600,2264,2477,2615)
DETAIL={35:(428,135),737:(516,583),1617:(1340,431),1618:(1324,63)}

def quality(photos,out,cropped=False):
    reference=Image.open(ROOT/'research/precision/sample-0.png')
    result=[]
    combo=Image.new('RGB',(3*412,4*261),(12,17,25))
    pen=ImageDraw.Draw(combo)
    for i,k in enumerate(PATHS):
        x,y=DETAIL[k]
        tested=photos[k] if cropped else photos[k].crop((x,y,x+408,y+243))
        t=261*i
        prior=reference.crop((0,t,408,t+243))
        dense=reference.crop((824,t,1232,t+243))
        row={'frame':k,'subframes':time_samples(k,6)}
        for j,(scan,legend) in enumerate(((prior,'Prior shutter'),(tested,'Final shutter'),(dense,'Dense reference'))):
            d=cv.absdiff(np.asarray(scan),np.asarray(dense))
            v=dict(mae=round(float(d.mean()),3),peak=int(d.max()),over8=int((d.max(2)>8).sum()))
            row[legend]=v
            combo.paste(scan,(412*j,t))
            pen.text((412*j+3,t+244),f'{k}    {legend}    MAE {v["mae"]}',(166,198,228))
        print(row,flush=True)
        result.append(row)
    combo.save(out/'sample.png',compress_level=2)
    save(out/'sample.json',result)

def compare_audit(folder):
    """Recheck measured native windows with the independently replayed archive."""
    from edges import WINDOWS,QUALITY
    captures={}
    for label,table in QUALITY.items():
        if not any(k in PATHS for k,x,y in table):continue
        image=Image.open(folder/'native'/(label+'.png'))
        for i,(k,x,y) in enumerate(table):
            if k not in PATHS:continue
            assert DETAIL[k]==(x,y)==WINDOWS[k]
            captures[k]=image.crop((0,i*264,408,i*264+243))
    assert set(captures)==set(PATHS)
    quality(captures,folder/'native',cropped=True)

def run(seconds=64):
    begin=time.monotonic()
    out=ROOT/'research/lock'
    out.mkdir(exist_ok=True,parents=True)
    identity=inspect()
    compare_first(out,identity.pop('reference'))
    data=json.loads((out/'screening.json').read_text('utf8'))
    unplanned=[q for q in data['changed'] if not any(a<=q<b for a,b,n in CORRECTIONS)]
    print('Matches',data['same'],'of',data['compared'],'unplanned',unplanned,report(ROOT),flush=True)
    if unplanned:raise ValueError(unplanned)
    palette=Palette()
    count=Separation()
    reader=Reader()
    stack={}
    protected={}
    cam=Film(1920,2.)
    keys=list(dict.fromkeys([*PATHS,*STATIONS,*RANDOM,*sorted(COLORS),*sorted(CHOSEN)]))
    for k in keys:
        budget(ROOT)
        img=cam.frame(k,6)
        protected[k]=hashlib.sha256(img).hexdigest()
        if k in PATHS:stack[k]=Image.fromarray(img)
        count.feed(k,img)
        palette.feed(k,img)
        reader.feed(k,img)
        if time.monotonic()-begin>seconds:break
    print('Exposed',len(protected),'of',len(keys),round(time.monotonic()-begin,3),report(ROOT),flush=True)
    if set(PATHS)<=protected.keys():quality(stack,out)
    if set(COLORS)<=protected.keys():palette.save(out/'readback')
    reader.finish(out/'readback')
    replay=[]
    for k in reversed(PATHS+RANDOM):
        if time.monotonic()-begin>seconds:break
        budget(ROOT)
        image=cam.frame(k,6)
        ok=hashlib.sha256(image).hexdigest()==protected[k]
        replay.append((k,ok))
        if not ok:raise ValueError(('Random access mismatch',k))
    del cam
    gc.collect()
    if set(STATIONS)<=protected.keys():count.write(out/'readback')
    assert inputs()[0]['hash']==identity['source']
    save(out/'identity.json',dict(**identity,frame_hashes=protected,replay=replay,
                                 elapsed=round(time.monotonic()-begin,3)))
    print('Random access',len(replay),'same. Identity',identity['source'],flush=True)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--audit')
    args=p.parse_args()
    if args.audit:compare_audit(ROOT/valid(args.audit))
    else:run()

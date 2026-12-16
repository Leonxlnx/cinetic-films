"""Inspect final H.264 frames against the absolute-time master renderer.
Run this native proof through the shared render queue after assembly.
"""
from pathlib import Path
import sys,math,argparse,json,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from paths import guard,ROOT,C,F,np,cv
from clockwork import FPS,FRAMES
import poster
import render as r

# A separate 1:1 inspection at pressure, the first edit, the wipe, shadows,
# grain transport, and the final vector plateau.
AREAS={
    0:(962,401),15:(970,700),164:(1412,703),538:(943,671),
    1193:(1469,611),1390:(962,233),1614:(853,603),
    2289:(1292,639),2628:(1158,408),2683:(961,521),
    2693:(934,528),2926:(927,660)
}
def luma(x):
    return cv.transform(x.astype('f'),np.array([[.2126,.7152,.0722]],'f'))
def measure(source,decoded):
    y=luma(source);z=luma(decoded)
    diff=cv.absdiff(y,z)
    mse=float(np.mean(diff*diff))
    metrics=dict(mean=round(float(diff.mean()),4),peak=round(float(diff.max()),3),
                 psnr_db=round(10.*math.log10(255.**2/max(1e-9,mse)),2),
                 pct_gt_12=round(float((diff>12.).mean()*100.),3))
    return y,z,metrics
def note(frame,body,text):
    legend=np.full((24,body.shape[1],3),22,'u1')
    cv.putText(legend,f'{frame}    {text}',(7,17),cv.FONT_HERSHEY_DUPLEX,.445,(158,202,234),1,cv.LINE_AA)
    return np.vstack([body,legend])
def detail(i,raw,dec):
    x,y=AREAS[i]
    region=np.s_[y-90:y+90,x-204:x+204]
    a=raw[region];d=dec[region]
    delta=np.minimum(255,cv.absdiff(a,d).astype('i')*4).astype('u1')
    return note(i,np.hstack([a,d,delta])[:,:,::-1],'Reference   /   decoded   /   absolute RGB difference x4')
def compare(movie,tag):
    master.check_video(movie,FRAMES,1920,True)
    receipt=json.loads((C/'master'/'mux.json').read_text(encoding='utf8'))
    if master.sha(movie)!=receipt['sha256']:raise ValueError('This file differs from the verified mux.')
    if master.signature()!=receipt['signature']:raise ValueError('This render recipe changed since assembly.')
    indices=set(AREAS)
    groups={}
    for c in master.CUTS[1:-1]:
        groups[c]={}
        indices.update(range(c-2,c+3))
    s=r.Studio(1920,1)
    r.prepare_stage(s);r.prepare_resonator(s)
    cards=[];notes=[];results=[]
    previous=None
    for i,img in poster.selected(movie,sorted(indices)):
        guard.budget(ROOT)
        raw=np.frombuffer(r.photo(s,i/FPS,0),'u1').reshape(1080,1920,3)
        encoded=np.asarray(img)
        y,z,entry=measure(raw,encoded)
        entry['frame']=i
        if previous is not None and previous[0]==i-1:
            _,y0,z0=previous
            entry.update(raw_motion=round(float(cv.absdiff(y0,y).mean()),3),
                         decoded_motion=round(float(cv.absdiff(z0,z).mean()),3),
                         previous_error=round(float(cv.absdiff(y0,z).mean()),3))
        previous=(i,y,z)
        if i in AREAS:notes.append(detail(i,raw,encoded))
        for boundary,shots in groups.items():
            if abs(i-boundary)<=2:
                thumb=cv.resize(encoded,(256,144),interpolation=cv.INTER_AREA)[:,:,::-1]
                shots[i]=note(i,thumb,'mean Y %.2f'%entry['mean'])
        results.append(entry)
        if i in master.CUTS or i in AREAS:print('Source comparison',entry,flush=True)
    for boundary,shots in groups.items():
        assert sorted(shots)==list(range(boundary-2,boundary+3))
        cards.append(np.hstack([shots[i] for i in sorted(shots)]))
    cv.imwrite(str(F/f'joins-{tag}.jpg'),np.vstack(cards),[cv.IMWRITE_JPEG_QUALITY,96])
    for key,part in enumerate((notes[:4],notes[4:8],notes[8:])):
        cv.imwrite(str(F/f'compare-{tag}-{key}.png'),np.vstack(part))
    result=dict(source=master.signature(),movie=receipt['sha256'],boundaries=master.CUTS,frames=results)
    (C/f'seams-{tag}.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(len(results),'native checks. Largest mean luma difference',max(q['mean'] for q in results),flush=True)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('movie',nargs='?',default='final.mp4')
    args.add_argument('--tag',default='final')
    arguments=args.parse_args()
    file=(ROOT/arguments.movie).resolve()
    if not file.is_relative_to(ROOT) or not re.fullmatch('[a-zA-Z0-9_-]+',arguments.tag):
        raise ValueError('Use project paths and a short local identifier.')
    compare(file,arguments.tag)


"""Inspect text interiors against the actual background after H.264.
Gate probes use the full-size Rec. 709 decode. The shutter already ran.
"""
from pathlib import Path
import sys,json,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import poster
import editor as e
import rhythms as rhythm
import repetitions as rep
from clockwork import FPS,T,CREATE
from paths import guard,ROOT,C,F,np,cv
import skia as sk

GROUPS={
   'choice':(155,[162,163,164,165]),
   'numeral':(513,[527,533,538,543]),
   'wipe':(1382,[1388,1389,1390,1391,1392,1393])
}
def isolate(label,b):
    # Reuse the production glyph shaping and exact compositor transform.
    data=np.zeros((1080,1920,4),'u1')
    info=sk.ImageInfo.Make(1920,1080,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,data,1920*4)
    c=surface.getCanvas()
    if label=='wipe':
        rep.title(c,'Repeat',960.,207.,135.,rep.PAPER,'Jost620',-.013,.5,1.)
    elif label=='numeral':
        rhythm.STEPS.place(c)
        e.text_ui(c,'7',e.STEP_X,rhythm.row_y(1),20.2,e.INK,k='Semibold')
        c.restore()
    else:
        original=(e.text_ui,e.rr,e.mini,e.pointer)
        def label_only(c,s,*args,**kw):
            if s=='Step Sequencer':original[0](c,s,*args,**kw)
        try:
            e.text_ui=label_only
            e.rr=e.mini=e.pointer=lambda *a,**kw:None
            e.chooser(c,b)
        finally:e.text_ui,e.rr,e.mini,e.pointer=original
    return data[:,:,3]>225

def measure(img,frame,kind):
    raw=np.array(img,dtype='u1')
    assert raw.shape==(1080,1920,3)
    b=frame/(T*FPS)
    mask=isolate(kind,b)
    y,x=np.nonzero(mask)
    assert len(x)>40
    left,right=int(x.min()),int(x.max())
    top,bottom=int(y.min()),int(y.max())
    if kind=='numeral':
        origin=rhythm.STEPS.map((590.,rhythm.row_y(1)))[0]
        front=origin+rhythm.STEPS.z*e.step_fill(7)
        bgcolor=np.where((x+.5<front)[:,None],raw[y,round(origin+33.)],raw[y,round(origin+161.)])
    else:
        # Flat horizontal areas on either side of the same words.
        bgcolor=np.median(np.stack([raw[y,left-13],raw[y,right+13]],1),axis=1)
    weights=np.array([.2126,.7152,.0722],'f')
    delta=np.abs((raw[y,x].astype('f')-bgcolor)@weights)
    weak=(delta<77.)
    props=dict(frame=frame,kind=kind,solid_pixels=len(x),weak=int(weak.sum()),
               weak_pct=round(float(100.*weak.mean()),4),p01=round(float(np.percentile(delta,1)),2),
               median=round(float(np.median(delta)),2))
    bounds=(left-23,top-12,right+24,bottom+13)
    crop=img.crop(bounds)
    return props,crop

def group(file,folder,kind):
    first,times=GROUPS[kind]
    if folder:path=folder/(kind+'.mp4')
    else:first=0;path=file
    for i,img in poster.selected(path,[v-first for v in times]):
        yield measure(img,i+first,kind)

def audit(folder=None,path=None,tag='master'):
    results=[]
    for kind in GROUPS:
        crops=[]
        for item,im in group(path,folder,kind):
            guard.budget(ROOT)
            results.append(item);crops.append(np.array(im)[:,:,::-1])
        width=max(c.shape[1] for c in crops)
        frames=[]
        for q in crops:
            frames.append(cv.copyMakeBorder(q,0,4,0,width-q.shape[1],cv.BORDER_CONSTANT,value=(18,18,18)))
        cv.imwrite(str(F/f'type-{tag}-{kind}.png'),np.vstack(frames))
        subset=[k for k in results if k['kind']==kind]
        print(kind,'highest weak percentage',max(d['weak_pct'] for d in subset),
              'lowest first percentile',min(d['p01'] for d in subset),flush=True)
    (C/f'type-{tag}.json').write_text(json.dumps(results,indent=2),encoding='utf8')
    return results

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--folder',help='Use short proofs in a common folder instead of the master')
    args.add_argument('--movie',default='final.mp4')
    args.add_argument('--tag',default='master')
    a=args.parse_args()
    audit(ROOT/a.folder if a.folder else None,ROOT/a.movie,a.tag)


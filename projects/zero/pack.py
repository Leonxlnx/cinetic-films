"""Build the standalone, offline interactive edition of the specimen."""
from pathlib import Path
import sys
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import base64, json, re, hashlib
from botanical_icons import ICONS
from garden import shader, COARSE, Pose, Garden
import cv2 as cv
cv.setNumThreads(1)

def pose_for(value,time=0,yaw=.16,aspect=16/9):
    u=value*value*(3-2*value)
    return Pose(open=value,yaw=yaw,elev=.375+.408*u,time=time,field=(.855+.439*u)*max(1.,1.26/aspect),
                target=.367-.199*u,distance=5.8,cy=.433 if aspect>=1 else .442,focal=.098,aperture=2.4)

# Alternative optical views for environments without a floating-point
# WebGL context. One square projection neatly covers either aspect ratio.
LEVELS=(0,5,10,15,21,*range(25,101,5))
EXTENT=3.24
SIDE=1920
FIELD_IMAGE=Z/'assets'/'flower-print.webp'

def field_plate(r):
    # The same engraved overhead view used as the model comes apart in
    # the film. The impression sits freely on the paper of the field notes.
    p=Pose(open=1.,yaw=1.05,elev=1.386,time=.56,field=1.286,target=.16,
           cy=.5,focal=.174,aperture=1.1,paper=1.,ink=(0.,0.,.935,0.))
    plate=r.render(p)
    x,y,w,h=cv.boundingRect((plate.min(axis=2)<230).astype('uint8'))
    side=.525*max(w,h)
    cx=x+w*.5
    cy=y+h*.5
    x0=max(0,round(cx-side));x1=min(SIDE,round(cx+side))
    y0=max(0,round(cy-side));y1=min(SIDE,round(cy+side))
    patch=plate[y0:y1,x0:x1]
    if abs(patch.shape[0]-patch.shape[1])>2:
        raise ValueError('Check the margin on the field-note engraving')
    detail=cv.resize(patch,(388,388),interpolation=cv.INTER_AREA)
    if not cv.imwrite(str(FIELD_IMAGE),detail,[cv.IMWRITE_WEBP_QUALITY,94]):
        raise IOError(FIELD_IMAGE)
    return hashlib.sha256(FIELD_IMAGE.read_bytes()).hexdigest()

def fallback_path(value):return Z/'assets'/f'fallback-{value:03d}.webp'

def provenance():
    h=hashlib.sha256()
    for p in (Z/'pack.py',Z/'garden.py',*sorted((Z/'gl').glob('*'))):
        if p.is_file():h.update(p.read_bytes())
    return h.hexdigest()

def fallback(single=False):
    guard.budget(Z,10)
    r=Garden(SIDE,SIDE,2,cached=True)
    label=provenance()
    variants={}
    try:
        print_sha=field_plate(r)
        for i in ((21,) if single else LEVELS):
            guard.budget(Z,10)
            p=pose_for(i/100.)
            p.cy=.5
            p.field*=EXTENT
            p.aperture=1.07
            target=fallback_path(i)
            if not cv.imwrite(str(target),r.render(p),[cv.IMWRITE_WEBP_QUALITY,88]):
                raise IOError(target)
            variants[i]=dict(size=target.stat().st_size,sha256=hashlib.sha256(target.read_bytes()).hexdigest())
            print(i,variants[i]['size'],'bytes',r.ctx.error,flush=True)
    finally:r.close()
    info=dict(source=label,poses=variants,plate=print_sha)
    (Z/'assets'/'fallback.json').write_text(json.dumps(info,indent=2))

def proof_views():
    path=Z/'assets'/'fallback.json'
    if not path.exists():return [],[]
    data=json.loads(path.read_text())
    if data['source']!=provenance():
        print('Still views are from an earlier shader revision.',flush=True)
        return [],[]
    views=[];levels=[]
    for level in LEVELS:
        if str(level) not in data['poses']:continue
        image=fallback_path(level).read_bytes()
        if hashlib.sha256(image).hexdigest()!=data['poses'][str(level)]['sha256']:
            raise ValueError(f'Check still view {level}')
        views.append('data:image/webp;base64,'+enc(image))
        levels.append(level)
    return levels,views

def enc(data):
    return base64.b64encode(data).decode()

def bundle(dest):
    if not (Z/'assets'/'Geist.ttf').exists():raise FileNotFoundError('Run source.py type first')
    levels,stills=proof_views()
    cameo=''
    if levels:
        print_data=FIELD_IMAGE.read_bytes()
        test=json.loads((Z/'assets'/'fallback.json').read_text())
        if hashlib.sha256(print_data).hexdigest()!=test.get('plate'):
            raise ValueError('Check the field-note engraving')
        cameo=f'<img width="100" height="100" alt="Engraved view of the same lotus from above" src="data:image/webp;base64,{enc(print_data)}">'
    data={
        'patches':COARSE,
        'points':shader('record.vert',browser=True),
        'store':shader('record.frag',browser=True),
        'vertex':shader('mesh.vert',browser=True),
        'plant':shader('plant.frag',browser=True),
        'shadowVertex':shader('mesh.vert',sun=True,browser=True),
        'shadow':shader('shadow.frag',browser=True),
        'quad':shader('sky.vert',browser=True),
        'finish':shader('finish.frag',browser=True),
        'stills':stills,'levels':levels,'extent':EXTENT
    }
    source=(Z/'site.html').read_text(encoding='utf-8')
    stamp=ICONS['BRAND'].replace('currentColor','#f3a5cc').encode('utf-8')
    sub=dict(FONT=enc((Z/'assets'/'Geist.ttf').read_bytes()),
             FAVICON='data:image/svg+xml;base64,'+enc(stamp),
             FIRST=stills[levels.index(21)] if 21 in levels else '',
             COUNT=str(len(stills)),CAMEO=cameo,
             DATA=json.dumps(data,ensure_ascii=True,separators=(',',':')),
             SCRIPT=(Z/'site.js').read_text(encoding='utf-8'),
             OFL=(Z/'assets'/'OFL.txt').read_text(encoding='utf-8'),**ICONS)
    source=re.sub(r'__([A-Z]+)__',lambda m:sub[m[1]],source)
    if re.search(r'__[A-Z]+__',source):raise ValueError('Unresolved placeholder in site')
    dest.write_text(source,encoding='utf-8')
    print(dest.name, dest.stat().st_size,'bytes',len(data['stills']),'fallback poses',flush=True)

if __name__=='__main__':
    if '--still-sequence' in sys.argv:fallback()
    elif '--poster' in sys.argv:fallback(single=True)
    bundle(Z/'Anthesis.html')

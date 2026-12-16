"""Local still assets for the lead's independent hands-on print, from the film rig."""
from views import *
from machine import *
from bird import Kingfisher
from typework import *
import json,hashlib

OUT=D/'print'
SCALE=25.
WIDTH=1850;HEIGHT=1234
BOX=(55.,51.25,1740.,1074.)
INK_AREA=20.5
def backing():
    OUT.mkdir(exist_ok=True)
    sf=surface(WIDTH,HEIGHT);can=sf.getCanvas();can.clear(0)
    corner=2.078*SCALE
    rect(can,0.,0.,WIDTH,HEIGHT,'#dddacf',radius=corner)
    rect(can,.75,.75,WIDTH-1.5,HEIGHT-1.5,'#fcf9ef',radius=corner-.75)
    # This file and all negative samples contain custom graphics only.
    identity.icon(can,WIDTH*.5,(CH*.5+22.46)*SCALE,2.313*SCALE,'#071963')
    image=pixels(sf).copy()
    a=image[:,:,3].astype('f4')/255.
    rgb=np.round(image[:,:,:3]/np.maximum(a[:,:,None],.0001))
    image[:,:,:3]=np.uint8(np.clip(rgb,0.,255.))
    Image.fromarray(image).save(OUT/'blank.png')
    x,y,w,h=BOX
    rect_paint=sk.Paint(AntiAlias=True)
    rect_paint.setBlendMode(sk.BlendMode.kClear)
    can.drawRoundRect(canvas_rect(x,y,w,h),INK_AREA,INK_AREA,rect_paint)
    rim=image.copy()
    rim[:,:,3]=pixels(sf)[:,:,3].copy()
    Image.fromarray(rim).save(OUT/'frame.png')
    info={
        'name':'Kiprill','units':'CSS px at 25 px/mm','size':[WIDTH,HEIGHT],
        'nominal_mm':[CW,CH,CT],'outerRadius':corner,
        'imageBox':dict(x=x,y=y,width=w,height=h,radius=INK_AREA),
        'blank':'blank.png','overlay':'frame.png',
        'files':[f'view-{j:02d}.jpg' for j in range(12)],
        'angleDegrees':dict(wingUp=22.78,wingDown=-20.22,slotStep=43./11),
        'logic':'Let a = clamp((22.78 - yawDegrees) * 11 / 43, 0, 11). Display floor(a). Transition to min(floor(a) + 1, 11) by smoothstep(0.424, 0.576, a - floor(a)).',
        'pose':'Rotate the physical print around Y. Positive yaw moves the right edge away. The print never advances at a held angle.',
        'access':'The twelve views show a blue kingfisher lifting its body through a downstroke. Moving from +22.78 to -20.22 degrees plays forward.',
        'placement':'The white plate may be used beneath a rounded crop. The optional frame overlay has an open center. The image is upright and does not include the border.',
        'material':dict(pitch_mm=.29,grooves=240,pitch_px=round(.29*SCALE,3),filter='Fade periodic shading between 7.3 and 3.2 screen pixels per groove.'),
        'source':'Original fictional camera, artwork, 3D kingfisher, optical mark and printed result for this project. No external media in these image files.'
    }
    (OUT/'print.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
    return info
def fingerprint():
    files=['bird.py','machine.py','postcard.py','shape.py','views.py','typework.py',
           'plume.frag','plume.vert','assets/InstrumentSans.ttf']
    stamp=hashlib.sha256()
    for name in files:stamp.update((D/name).read_bytes())
    return stamp.hexdigest()
def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def export():
    receipt=P/'print-source.json'
    version=fingerprint()
    if receipt.exists():
        note=json.loads(receipt.read_text(encoding='utf8'))
        if note['source']==version and all((OUT/k).is_file() and digest(OUT/k)==v for k,v in note['files'].items()):
            print('Local twelve-view source verified',flush=True)
            return
    info=backing()
    c=gl.create_standalone_context(require=330)
    b=Kingfisher(c)
    out=Target(c,1740,1074,samples=4)
    for k,item in enumerate(info['files']):
        pp,ph=burst(k)
        b.draw(out,pp,phase=ph,bg=.14)
        rgb=out.read()
        tmp=P/('making-'+item)
        Image.fromarray(rgb).save(tmp,quality=95,subsampling=0,optimize=True)
        tmp.replace(OUT/item)
        guard.budget(D,10)
    b.release();out.release();c.release()
    paths=['print.json','blank.png','frame.png']+info['files']
    note=dict(source=version,files={name:digest(OUT/name) for name in paths})
    receipt.write_text(json.dumps(note,indent=2),encoding='utf8')
    print('Local still views',len(info['files']),sum(k.stat().st_size for k in OUT.glob('*')),flush=True)
if __name__=='__main__':
    if 'sources' in sys.argv:export()
    else:backing()

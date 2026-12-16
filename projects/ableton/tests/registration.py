"""Measure the shared projection of the editor, keycaps and printed mark.
No OpenGL context or image sequence is needed for this geometry test.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cut
import cinema
import repetitions as rep
import iron
from clockwork import FPS,T,soft,exp,sin
from paths import np,C
import json

class Book:
    def __init__(self):
        self.factories=dict.fromkeys(('head','hoop','beater','coil','dust'))

def project(camera,points):
    lens=camera.lens()['cam'].astype(float)
    xyz=np.column_stack((points,np.ones(len(points))))
    p=xyz@lens.T
    assert (p[:,3]>.025).all()
    screen=p[:,:2]/p[:,3:4]
    return np.array([960.,540.])+screen*np.array([960.,-540.])

def rectangle(x,y,z,w,h):
    return [(x+u*w*.5,y+v*h*.5,z) for u,v in [(-1.,1.),(1.,1.),(1.,-1.),(-1.,-1.)]]

def difference(matrix,expected):
    return float(np.max(np.abs(matrix-np.array(expected))))

def editorial(b):
    cam,ex,s,objects=cut.studio_keys(b)
    gate=cut.exterior_gate(24.) if b==24. else rep.START
    pads=[o for o in objects if o.name in ('active','silent')]
    assert len(pads)==55
    errors=[]
    for o in pads:
        x,y,z=o.obj[:3,3]
        px,py=gate.map((rep.MID_X+x*rep.DX,rep.MID_Y-y*rep.DX))
        corners=rectangle(x,y,z,(rep.DX-4.)/rep.DX,70./rep.DX)
        target=rectangle(px,py,0.,(rep.DX-4.)*gate.z,-70.*gate.z)
        errors.append(difference(project(cam,corners),np.array(target)[:,:2]))
    return max(errors)

def keys():
    cam,ex,s,objects=cut.repeater(52.)
    pads=[o for o in objects if o.name=='fourTop']
    errors=[]
    for j,key in enumerate(pads):
        q=key.obj[:3,3]
        corners=rectangle(*q,iron.BW,iron.BH)
        target=rectangle(960.+(j-1.5)*rep.BAR_PITCH,540.,0.,rep.BAR_WIDTH,-rep.BAR_HEIGHT)
        errors.append(difference(project(cam,corners),np.array(target)[:,:2]))
    return max(errors)

def lock():
    errors=[]
    for b in [91.74,91.87,92.,92.5,92.9,93.2]:
        gate=cut.image_gate(b)
        camera=cut.camera_gate(gate)
        point=rectangle(0.,0.,0.,45.*.0295,21.*.0295)
        target=rectangle(gate.x,gate.y,0.,gate.w,-gate.w*21./45.)
        errors.append(difference(project(camera,point),np.array(target)[:,:2]))
    return max(errors)
def hit():
    camera,ex,s,objects=cut.intro(15/(FPS*T))
    tip=next(o for o in objects if o.name=='beater')
    face=tip.obj[2,3]+.021*s.compression
    wave=.011*sin(s.hit*94.+.6)*exp(-max(s.hit,0.)*14.)*soft(s.hit,-.02,.022)
    membrane=s.power*(wave-.042*exp(-(s.hit/.035)**2)*soft(s.hit,-.012,.003))-.002
    assert s.rise<1e-6 and abs(face-membrane)<1e-6 and s.compression>.9
    return float(abs(face-membrane))

def checks():
    registry=Book()
    cut.prepare_stage(registry);cut.prepare_resonator(registry)
    for b,take in [(2.1,cut.intro),(27.,cut.studio_keys),(55.1,cut.repeater),
                   (59.6,cut.rings),(79.,cut.result),(89.1,cut.result),(92.7,cut.result)]:
        camera,ex,s,objects=take(b)
        assert np.isfinite(camera.lens()['cam']).all()
        assert np.isfinite(ex.light()['light']).all()
        missing={o.name for o in objects if o.name not in registry.factories}
        assert not missing,missing
    result=dict(beat24_px=editorial(24.),beat36_px=editorial(36.),beat52_px=keys(),
                mark_px=lock(),tip_gap_in_radii=hit())
    (C/'registration.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(result,flush=True)
    assert max(result.values())<.05
if __name__=='__main__':checks()


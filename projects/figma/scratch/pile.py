"""A/B bristle lay, thin seam occlusion, body grain and reflected light."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import render
from edit import frame

PATCH={
'ball.frag':[
('    vec3 lit=glint(n,eye,contact);',
'''    // Perturb the nap normal in local coordinates so it stays attached.
    vec3 tufts=vec3(nap.g,crossFuzz.a,nap.b);
    vec3 tuft=world(tufts-local*dot(local,tufts));
    vec3 pileNormal=normalize(n+.085*tuft);
    vec3 lit=glint(pileNormal,eye,contact);'''),
('(.064*fibers+.017*nap.g+.012*crossFuzz.b+.016*low.a)*vec3(.98,.81,.87);',
'''(.078*fibers+.015*nap.g+.014*crossFuzz.b+.017*low.a)*vec3(.98,.81,.87)*(.39+.61*sqrt(contact));'''),
('        col*=1.-.33*ao;','        col*=1.-.42*ao;'),
('        rubber*=1.-.22*ao-.09*depth;',
'''        rubber*=1.-.32*ao-.07*depth;
        rubber+=vec3(.038,.041,.046)*exp(-pow(groove/.016,2.));''')],
'fiber.vert':[
('    float d=abs(seamDistance(p,tangent));','    float sd=seamDistance(p,tangent);\n    float d=abs(sd);'),
('    vec3 axis=drift*cos(a)+cross(p,drift)*sin(a);',
'''    vec3 axis=drift*cos(a)+cross(p,drift)*sin(a);
    // Near the curved rubber channel, the last tufts bend over its edge.
    axis=mix(axis,-tangent*sign(sd),.64*(1.-smoothstep(.047,.079,d)));'''),
('    vec3 direction=world(axis)*(.009+.025*glintAmt*glintAmt);',
 '    vec3 direction=world(axis)*(.010+.028*glintAmt*glintAmt);'),
('    base=glint(normal,eye,ground(n))+shade*.31+vec3(.0,.015,.022);',
'    base=glint(normal,eye,ground(n))+shade*.37+vec3(.0,.011,.014);'),
('mix(.91,.42,smoothstep(.1,.45,face));','mix(.92,.56,smoothstep(.1,.45,face));')],
'court.frag':[
('    light*=1.-occ*.56;',
'''    light*=1.-occ*.56;
    // Diffuse return from the underside into the pale paint under the ball.
    float bounce=exp(-dot(a,a)*.88-1.42*max(0.,height-squish.y));
    light+=vec3(.094,.108,-.019)*bounce*mix(.24,1.,paint);''')]
}
def adapt(source,name):
    for old,new in PATCH.get(name,[]):
        if old not in source:raise ValueError(old)
        source=source.replace(old,new)
    return source

def compare():
    old=render.source
    slots=[(.31,766,291),(2.07,935,845),(42.0,1406,481),(48.,960,540),(54.077,997,910),(72.39,1099,478)]
    q=np.full((len(slots)*264-4,2*572-4,3),37,np.uint8)
    for i in range(2):
        render.source=old if not i else lambda name:adapt(old(name),name)
        stage=render.Stage(960,1,'gl')
        try:
            for j,(b,cx,cy) in enumerate(slots):
                guard.budget(ROOT)
                data=np.frombuffer(stage.photo(frame,b,1),np.uint8).reshape((540,960,3))
                left=min(max(0,cx//2-284),960-568)
                top=min(max(0,cy//2-130),540-260)
                q[j*264:j*264+260,i*572:i*572+568]=data[top:top+260,left:left+568]
        finally:stage.close()
    cv.imwrite(str(S/'pile-choices.png'),q[:,:,::-1])
if __name__=='__main__':compare()

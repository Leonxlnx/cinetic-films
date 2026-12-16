"""One physical cover from the registered sketch to the opening boards."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
DESK=(D/'desk.py').read_text('utf8')
POP=(D/'theatre.py').read_text('utf8')
CUT=(D/'cut.py').read_text('utf8')
desk=DESK[:DESK.index('    table(s,0,light)')].replace('def return_to_desk(s,b):','def desk_camera(s,b):').replace('focus=-21.*p,aperture=.29,focal=1.91)','focus=-21.*p,aperture=.26,focal=1.91,coverage=1.8)')+"""    return 4.2*p-3*up,turn,light
"""+DESK[DESK.index('def test():'):].replace(',(38.,return_to_desk),(41.36,return_to_desk),(43.,return_to_desk)','')
pop=POP.replace('def block(s,cover):','def block(s,cover,proof=None):').replace('    if cover:s.card(print_art(s,True),400.,0.,27.)',"""    if cover:
        if proof is None or proof[0]>0.:
            s.card(print_art(s,True),400.,0.,27.)
        if proof is not None:
            turn,light=proof
            leaf(s,print_art(s,False),turn,x=400.,z=27.+3.*ramp(turn,0.,.04),lit=light)""").replace('def cyclorama(s):','def cyclorama(s,light=1.):').replace('uv=uv,surface=(8600.,8600.))','uv=uv,surface=(8600.,8600.),lit=light)').replace("""    s.cam(*position,span=span,rx=rx,ry=ry,rz=rz,focus=-21.+109.*lift,
       aperture=.26+.19*lift,focal=1.91-.17*lift,sun=(.36-.11*lift,.52-.12*lift),coverage=1.8)""","""    proof=None
    light=1.
    tilt=4.2-3.*ease(b,43.25,45.,2.15)
    if b<42.68:
        # Keep the physical boards, spine and contact shadows as the sketch turns.
        tilt,turn,light=desk_camera(s,b)
        proof=(turn,light)
    else:
        s.cam(*position,span=span,rx=rx,ry=ry,rz=rz,focus=-21.+109.*lift,
          aperture=.26+.19*lift,focal=1.91-.17*lift,sun=(.36-.11*lift,.52-.12*lift),coverage=1.8)""").replace('    tilt=4.2-3.*ease(b,43.25,45.,2.15)\n    spine=', '    spine=').replace('            cyclorama(s)','            cyclorama(s,light)').replace('if b<44.04:stamp(s,1.8,2,','if b<44.04:stamp(s,min(1.8,b-39.),2,').replace('with s.group(ry=-opening):block(s,True)','with s.group(ry=-opening):block(s,True,proof)')
cut=CUT.replace('    elif b<42.68:return_to_desk(s,b)\n','')
if '--candidate' in sys.argv:
    for dest,part in [('desk',desk),('theatre',pop),('cut',cut)]:
        compile(part,dest,'exec')
        (D/'cache'/f'bound_{dest}.py').write_text(part,'utf8')
    sys.exit(0)
from cut import *
ns={};exec(compile(desk,'desk','exec'),ns)
st={};exec(compile(pop,'theatre','exec'),st)
st['desk_camera']=ns['desk_camera']
s=Press(608)
def take(b,revision):
    guard.budget(D);s.start()
    if revision:st['change_time'](s,b)
    elif b==38.:return ui_image(s,b,b)
    else:film(s,b)
    s.expose()
    return s.read()
rows=[]
for b in (38.,39.7,40.46,41.28,42.67999,42.68001):
    a=take(b,False);z=take(b,True)
    if b==42.67999: pair=(a,z)
    if b==42.68001:
        for i,k in enumerate([a,z]):
            diff=np.abs(k.astype('f4')-pair[i]).mean(axis=2)
            print('Bound' if i else 'Original',diff.mean(),diff.max(),(diff>12.).mean())
    shot=np.hstack([a[:,:,::-1],z[:,:,::-1]])
    rows.append(cv.resize(shot,(832,234),interpolation=cv.INTER_AREA))
cv.imwrite(str(D/'prev/binding.png'),np.vstack(rows))
s.release()

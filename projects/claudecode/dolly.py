"""Macro lens and handoff studies for the proposal, acceptance and test."""
from proofs import *
from dataclasses import replace
from replay import unproject
import approval
import bounds
import turn
import firstlight
import gc

PATHS=((approval.edit_pose,902.,952.),(approval.updated_pose,1115.,1214.),
       (bounds.bash_pose,1322.,1396.),(turn.reader,552.,619.),(firstlight.plate_at,145.,189.))

def backwards(travel,centre,screen):
    return centre(*unproject(travel,screen))

def validate(tag):
    chosen={}
    for path,start,last in PATHS:
        errors=[]
        speed=[]
        for f in np.linspace(start,last,29):
            lens=StageExposure(path,float(f),.31)
            before,after=lens.matrices()
            x,y=path(f)(784.,611.)
            p,q=path(f-.155),path(f+.155)
            for s in ((240.,185.),(1650.,825.),(x,y)):
                a=backwards(p,path(f),s)
                b=backwards(q,path(f),s)
                dx,dy=lens.variation(*s)
                errors.append(hypot(a[0]-b[0]-dx,a[1]-b[1]-dy))
                speed.append((f,hypot(dx,dy),s,dx,dy))
        a=max(speed,key=lambda r:r[1])
        print(path.__name__, 'peak screen sweep %.1f at %.1f'%(a[1],a[0]),'placement error',max(errors))
        assert max(errors)<1e-5
        chosen[path.__name__]=dict(peak=a[1],time=a[0],x=a[2][0],y=a[2][1],max_error=max(errors))
    exportjson('test/'+tag+'-projections.json',chosen)

def pull(t,choice):
    early=wind(986.,1048.,t,.58,2.4)
    settle=wind(1044.,1090.,t,.46,2.51)
    if choice==1:
        y=329.+104.*early+76.*settle
        tilt=.027*(1.-early)-.017*settle
        aperture=5.8+2.6*settle
    elif choice==2:
        y=273.+152.*early+94.*settle
        tilt=.065*(1.-early)-.036*settle
        aperture=6.9+2.7*settle
    else:
        y=199.+226.*early+104.*settle
        tilt=.081*(1.-early)-.053*settle
        aperture=9.+1.53*settle
    return tilt,1.,y+604.*tilt,aperture

class Lift(Canvas):
    option=0
    def lens(self,focus=DOF_NONE,shift=(.0,.0,.0,.0),spot=(X,Y,-3.,-1.),grade=(1.,1.,1.),grain=.003,path=None):
        f=self.frame
        v=self.option
        if not v:
            if 901.<f<953.:
                dv=velocity(lambda at:wind(901.,953.,at,.442,2.72),f,.42)
                return super().lens(focus,(-416.*dv,-152.*dv,-.69*dv,0.),(657.,552.,43.,650.),grain=grain)
            if 1114.<f<1215.:
                vy=velocity(lambda at:-650.*wind(1143.,1215.,at,.492,2.6),f,.44)
                return super().lens(shift=(0.,vy,0.,0.),grain=grain)
            return super().lens(focus,shift,spot,grade,grain,None)
        if 986<=f<=1109:
            return super().lens(pull(f,v),grain=grain)
        action=next(fn for fn,low,high in PATHS if low<=f<=high)
        span=(.0,.216,.307,.42)[v]
        power=(.0,.03,.19,.38)[v]
        shutter=StageExposure(action,f,span,power)
        return super().lens(focus,grade=grade,grain=grain,path=shutter)

def examples(phase):
    def edit(f):return approval.edit_pose(f)(862.,approval.TOP+341.)
    def hint(f):
        px=approval.LEFT+54.+5.*approval.STEP+len('Yes, allow all edits during this session (shift')*approval.STEP
        return approval.edit_pose(f)(px,approval.TOP+588.)
    def post(f):return approval.updated_pose(f)(1113.,690.)
    def bash(f):return bounds.bash_pose(f)(336.,bounds.ORIGIN[1]+166.)
    if phase=='primary':
        return ((923,edit),(999,hint),(1178,post),(1364,bash))
    if phase=='follow':
        return ((915,edit),(933,edit),(1062,hint),(1182,post))
    raise ValueError(phase)

def study(tag,phase):
    validate(tag)
    c=Lift(W)
    paper=[]
    cards=[]
    j=[]
    readings=[]
    for f,point in examples(phase):
        guard.budget(ROOT,10)
        x,y=point(f)
        x=round(clamp(x,198,W-198))
        y=round(clamp(y,77,H-77))
        print(f,x,y)
        for option in range(4):
            c.option=option
            c.start(f)
            if f<1110:approval.edit_plate(c,f)
            elif f<1308:approval.updated(c,f)
            else:bounds.bash(c,f)
            img=c.image()
            crop=img.crop((x-197,y-76,x+197,y+76))
            cards.append(crop)
            paper.append(img.resize((352,198),Image.Resampling.LANCZOS))
            levels=np.asarray(crop.convert('L'),dtype='f4')
            dx=np.mean(abs(np.diff(levels,axis=1)))
            dy=np.mean(abs(np.diff(levels,axis=0)))
            readings.append(dict(f=f,j=option,x=x,y=y,brightness=round(float(levels.mean()),2),
                high=int(np.quantile(levels,.995)),gradient=[round(float(t),3) for t in (dx,dy)]))
    exportjson('test/'+tag+'.json',readings)
    make_grid(cards,4).save('proof/'+tag+'-native.png',compress_level=2)
    make_grid(paper,4).save('proof/'+tag+'-screen.png',compress_level=2)
    c.gpu()
    c.release()
    del c
    gc.collect()
if __name__=='__main__':study(*sys.argv[1:])


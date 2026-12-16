"""Early gait checks in artwork space, independent of the editor transform."""
from measure import *
def local(t):
    if t<232:return intro.enter(t)[0]
    if t<651:return pin.body_act(t)[0]
    return bp.place_dog(t)[3]
def contacts(t):
    g=local(t)
    items={}
    for i,(fore,near,r,sole) in enumerate(g.legs()):
        j=dog.joint(r,sole,fore,near)
        items[(fore,near)]=(sole.x,sole.y,j.extension,sole.roll)
    return items
def report(a,b,d=.5):
    sets=[]
    for t in np.arange(a,b,d):
        sets.append((float(t),contacts(t)))
    print('interval',a,b,'step',d)
    for k in sets[0][1]:
        phases=[];series=[];prev=None;show='FL' if k==(True,True)else 'FR' if k[0]else 'HL' if k[1]else 'HR'
        for t,feet in sets:
            x,y,reach,roll=feet[k]
            if y>=-.001:
                if prev is None:
                    phases.append((t,t,x,0.))
                else:
                    s,e,x0,max_shift=phases[-1]
                    phases[-1]=(s,t,x0,max(abs(x-x0),max_shift))
                prev=(t,x)
            else:prev=None
            series.append((reach,t))
        max_reach,tm=max(series)
        drift,ss,ee=max([(disp,s,e)for s,e,x0,disp in phases] or [(0,0,0)])
        print(show,len(phases),'plants','worst drift',round(drift,4),ss,ee,'max ext',round(max_reach,3),'at',tm)
def feet():
    # Independent reference, Skia's tight Bézier bounds after rotation.
    p=path(dog.PAW_PATH,True)
    obs=[]
    for angle in range(-180,181):
        trial=P(p)
        mat=sk.Matrix()
        mat.setRotate(angle,0,0)
        trial.transform(mat)
        actual=trial.computeTightBounds().bottom()
        support=dog.toe_profile(angle)[0]
        obs.append((abs(actual-support),angle))
    print('maximum solver/curve difference',max(obs),'at a one-degree sample')
    assert max(obs)[0]<1.e-4
if __name__=='__main__':
    feet()
    report(90,232);report(232,651);report(651,739);report(798,871);report(916,981)

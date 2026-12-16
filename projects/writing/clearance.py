"""Sample the projected outline and raised edges next to each moving period."""
from depthstudy import *
from scipy.spatial import cKDTree
from receipt import save

@lru_cache(None)
def sampling(i):
    width,rings=outline(HEADS[i])
    dot=rings[-1]+[4./512,.302]
    left=np.concatenate([q for q in rings[:-1]])+[4./512,.302]
    left=left[left[:,0]>width-.43]
    return width,dot,left

def measure(frame,style=5,extra=.0,limit=None):
    t=frame/60.
    age=t-17.25
    state=viewtime(age)
    i=state['k']
    view=state['view']
    u=state['u0']; push=state['force']
    l,_,_,_,width,_=Entries[i]
    length,dot,edge=sampling(i)
    dot=dot+[extra,0.]
    actor=(ceil((length+extra)*512+8))/512.
    top=min([426.,462.,360.][i],1410/actor)
    top*=1.+.054*pulse(u,.074,.27)-.041*ramp(u,.20,1.6)
    em=mix(state['em']*width/actor,top,push)
    strength=push*(1.-.33*ramp(u,.25,1.15))
    lift=push*min(1.,pow(push,.7))*(1.+.12*cos(3*u))
    vec=np.array([[-65.,52.,-68.][i],[16.,19.,14.][i],-130.])*lift
    spin=view['spin']
    change=shift(t,style)
    if change:
        spin=change[0]@spin
        vec+=change[1]
    eye=view['eye'];move=view['move'];lens=view['lens']
    def points(letters):
        s=np.zeros((len(letters),3))
        s[:,:2]=em*(letters-[actor*.5,0.])
        return s
    def project(p):
        a=p@spin.T+move-eye
        return np.array([960.,540.])+lens*a[...,:2]/(lens-a[...,2:])
    def sweep(q,d,flex):
        side=q[:,None,:]+vec*d
        side[:,:,0]+=flex*d[:,:,0]*(1.-d[:,:,0])*(-.12*q[:,None,1]-76.)
        side[:,:,1]+=flex*(d[:,:,0]-.5*d[:,:,0]**2)*(.12*q[:,None,0]+34.)
        return project(side).reshape((-1,2))
    stop=points(dot)
    base=points(edge)
    pivot=.5*(stop.min(axis=0)+stop.max(axis=0))
    n=np.linalg.norm(project(pivot+vec)-project(pivot))
    cap=1.
    flex=.63*strength
    if limit is None and i>0:limit=[.0,.053,.028][i]
    if limit is not None:cap=min(1.,limit*em/max(.01,n))
    depths=np.linspace(.0,1.,15)[None,:,None]
    stopcloud=sweep(stop,depths*cap,flex if limit is None else .0)
    lettercloud=sweep(base,depths,flex)
    near=cKDTree(lettercloud).query(stopcloud)[0]
    return dict(frame=frame,face=i,near=float(near.min()),em=em,side=float(n*cap))

def check():
    log=[]
    for i,span in ((1,range(1250,1323,2)),(2,range(1389,1517,3))):
        for add in (.0,.012,.021):
            row=[measure(f,extra=add)for f in span]
            item=min(row,key=lambda r:r['near'])
            print(DETAILS[i],add,round(item['near'],2),'at',item['frame'],round(max(x['side']for x in row),2),flush=True)
            log.append(dict(face=DETAILS[i],extra=add,nearest=item,measurements=row))
    save(V/'projected-gaps.json',dict(note='Sampled Euclidean minimum between the edge points of the previous letter and stop, 15 depth intervals. Distances in native camera pixels.',runs=log))
if __name__=='__main__':check()


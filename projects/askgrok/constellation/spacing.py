"""Compare projected group arrangements at editorial beats without drawing frames.

Keep the world-space parallax, but move a cluster within the original composition
where two sharp sets of messages would otherwise become simultaneously illegible.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from constellation.network import *
import json

STAMPS=np.asarray([693.,704.,711.,717.,721.,726.,730.,733.,737.,741.,744.,748.,
                  752.,757.,762.,767.,773.,780.,787.,795.,804.,812.,820.,829.,837.,845.])
VIEWS=[camera(t) for t in STAMPS]
BASIS=A([view.axes for view in VIEWS])
EYES=A([view.xyz for view in VIEWS])
FOCUS=A([view.focus for view in VIEWS])
APERTURE=A([view.opening for view in VIEWS])
HEIGHT=1080.
WIDTH=1920.

def rectangles(xyz):
    # xyz is targets x frames x corners x screen coordinates.
    lo=np.minimum(np.maximum(xyz[...,:2].min(axis=-2),[0.,0.]),[WIDTH,HEIGHT])
    hi=np.minimum(np.maximum(xyz[...,:2].max(axis=-2),[0.,0.]),[WIDTH,HEIGHT])
    extent=np.maximum(0.,hi-lo)
    area=extent[...,0]*extent[...,1]
    return np.concatenate([lo,hi,area[...,None]],axis=-1)

def candidates(group,offsets):
    plan=ARRANGEMENT[group.n]
    center=camera(plan[0])
    vectors=np.asarray(offsets)*plan[3]/F@center.axes[:,:2].T
    # Four editorial corners, enclosing the avatars and actual visible type.
    width=max(layout(msg).width for msg in group.messages)
    high=layout(group.messages[-1]).height
    points=A([group.poses[0].world(-12.,-14.),group.poses[0].world(width+9.,-14.),
              group.poses[-1].world(width+9.,high+13.),group.poses[-1].world(-12.,high+13.)])
    coords=(points[None,:,:]+vectors[:,None,:])[:,None,:,:]
    transformed=(coords-EYES[None,:,None,:])@BASIS[None,:,:,:]
    z=transformed[...,2]
    xy=transformed[...,:2]*F/np.maximum(z[...,None],120.)+CENTER
    rect=rectangles(xy)
    depth=z.mean(axis=2)
    blurred=APERTURE[None,:]*np.abs(FOCUS[None,:]/np.maximum(depth,NEAR)-1.)
    clarity=(.14+.91*np.exp(-blurred*.39))*group.level
    amp=np.clip((z.min(axis=2)-144.)/392.,0.,1.)*np.clip(rect[:,:,4]/4500.,0.,1.)
    weight=clarity*amp
    return np.concatenate([rect,weight[...,None]],axis=-1)

def primary():
    main=[]
    for fig in PICKS:
        spans=[]
        for t,view in zip(STAMPS,VIEWS):
            block=layout(fig.msg)
            loc=fig.label(t)
            q=view.lens(loc)
            hull=projected(q,corners(block.width+150.,block.height+115.,-75.,-58.))
            b=rectangles(hull)
            power=fig.present(t)*fig.hold(t)*1.6
            spans.append(np.append(b,power))
        main.append(spans)
    return A(main)

def area_penalty(new,others):
    a=new[:,None,:,:]
    b=others[None,:,:,:]
    lo=np.maximum(a[...,:2],b[...,:2])
    hi=np.minimum(a[...,2:4],b[...,2:4])
    delta=np.maximum(0.,hi-lo)
    overlap=delta[...,0]*delta[...,1]
    common=overlap/np.maximum(np.minimum(a[...,4],b[...,4]),1200.)
    effect=a[...,5]*b[...,5]
    return ((common**1.5+common*.48)*effect).sum(axis=(1,2))

def objective(c,offsets,others,initial):
    overlap=area_penalty(c,others)
    dx,dy=np.asarray(offsets).T
    dist=.64*((dx/300.)**2+(dy/217.)**2)
    desired=np.sum(initial[0,:,4]*initial[0,:,5])
    coverage=(c[:,:,4]*c[:,:,5]).sum(axis=1)/max(1.,desired)
    low=15.*np.maximum(0.,.78-coverage)**2
    return overlap+dist+low

def spacing():
    groups=network()
    n=len(groups)
    picks=primary()
    old=[candidates(g,[(0.,0.)]) for g in groups]
    field=np.concatenate(old,axis=0)
    offset=np.zeros((n,2))
    print('initial score',sum(area_penalty(field[k:k+1],np.concatenate([np.delete(field,k,axis=0),picks]))[0] for k in range(n)))
    for radius in (118.,65.,34.,17.):
        for k in np.argsort([g.level for g in groups]):
            others=np.concatenate([np.delete(field,k,axis=0),picks])
            trial=[offset[k]+A([dx,dy])*radius for dx in (-2,-1,0,1,2) for dy in (-2,-1,0,1,2)]
            trial.append(A([0.,0.]))
            proposals=candidates(groups[k],trial)
            score=objective(proposals,trial,others,old[k])
            best=int(np.argmin(score))
            offset[k]=trial[best]
            field[k]=proposals[best]
    print('final score',sum(area_penalty(field[k:k+1],np.concatenate([np.delete(field,k,axis=0),picks]))[0] for k in range(n)))
    print('offsets',np.rint(offset).astype(int).tolist())
    print('coverage now',np.rint(np.sum(field[:,:,4],axis=0)/(WIDTH*HEIGHT)*100.).astype(int).tolist())
    (HERE/'trial-offsets.json').write_text(json.dumps((offset.astype(int)+A(SHIFTS)).tolist()),encoding='utf-8')
if __name__=='__main__':
    guard.budget(HERE.parent,10)
    spacing()

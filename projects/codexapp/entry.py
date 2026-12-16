"""Opening demonstration, the ownership of a point and its browser gesture."""
from motion import *
from drawer import *
INTRO='Point to it in Codex.'
INITIAL=fit(MX,MY,1.319,942.,603.)
MIDDLE=fit(MX,MY,1.465,949.,545.)
FULL=fit(DW*.5,DH*.5,.996)
CUTIN=fit(*ANNOTATE,4.724,948.,477.)
def title_target(g):
    # Same face, letter spacing, x and baseline for the editorial and in-app word.
    track=TTRACK
    h=76.
    ox,oy,z=center(g,INTRO,h,'display',track)
    index=INTRO.index('C')
    run=g.press.layout('display',INTRO,track)[0]
    icon=g.press.layout('display','Codex',track)
    x0=next(row[0]for row in run if row[5]==index)-icon[0][0][0]
    px=ox+z*(x0+icon[1][0])
    py=oy+z*.5*(icon[1][1]+icon[1][3])
    return fit(TX,TY,z/TEM,px,py), (ox,oy,z,px,py)

INCLINE=.101
SPLIT_END=91.
TITLE_IN=80.
def showpage(scene,f,variant=0):
    cam=lenslock(INITIAL,MIDDLE,coast(f,20.,67.),MX,MY)
    if variant==1:cam=fit(MX,MY,1.657,954.,547.)
    elif variant==2:cam=fit(MX,MY,1.354,1052.,612.)
    x,y=point(cam,MX,MY)
    r=cam[2]*292.
    if f<17.:
        u,v=arc((1.53,.624),(.838,.262),ramp(f,-11.,17.)**1.5,.0,-.054)
    else:
        z=1.-(1.-ramp(f,17.,63.))**2.23
        u,v=arc((.838,.262),(.013,.218),z,.0,.059)
    v+=INCLINE*smooth(f,-6.,17.)*(1.-smooth(f,17.,38.))
    c=1.-coast(f,55.,69.)
    k=arrive(f,16.,53.,.031)
    spin=coast(f,21.,85.)
    ang=(-15.*k+5.*spin,-11.*k-7.*spin,8.-19.*k-7.*spin)
    t=Session(cam=cam,model=8,markRadius=292.,sky=.71,phase=-.03+.23*k,
        cursor=(x+u*r,y+v*r,93.-6.*k,.0,c,False),
        hover=k,pointer=(u,v),tilt=ang,flash=align(f,22.,64.,-.65,1.58),glow=punch(f,41.,15.,20.))
    return t

def spread(f,session):
    x,y=point(session.cam,MX,MY)
    z=session.cam[2]
    # At the cut from the website, the profile, cursor and projected scale are identical.
    u,v=session.pointer
    k=session.hover
    a=coast(f,62.,103.)
    travel=coast(f,82.,172.)
    release=ease(f,166.,211.,2.15)
    p=align(f,62.,101.,0.,1.,ease)
    r=mix(mix(z*session.markRadius,1062.,p),897.,travel)
    rot=pair(session.tilt,(12.,-7.5,11.),a)
    rot=pair(rot,(9.,9.,22.),travel)
    rot=pair(rot,(-14.,23.,42.),release)
    gap=.832*ease(f,65.,SPLIT_END,2.14)+.284*travel+1.86*release
    shine=mix(session.flash,-1.62,coast(f,62.,78.))
    shine=shine if f<79. else mix(-1.62,1.7,coast(f,109.,192.))
    return pose(k,r,mix(x,960.,a),mix(y,540.,a),rot=rot,n=6,
        spin=(-.31+.46*k+.14*v)+.31*travel,focus=.253,shine=shine,
        gesture=(.53*k*(1.-a),gap,u,v),model=8,finish=4,
        wave=k*.25+.16*travel,bump=session.glow)

def intro(scene,f,variant=0):
    q=scene.ui
    if f<62.:
        desktop(scene,showpage(scene,f,variant))
        return
    target,word=title_target(q)
    if f<206.:
        scene.clear()
        t=showpage(scene,f,variant)
        info=spread(f,t)
        # Fill exposure behind the same view. The camera has not jumped at the gate.
        edge=ease(f,62.,79.,2.)
        if edge<1.:
            q.sky(t.phase,t.sky)
            g=scene.draw.group(t.cam,alpha=1.-edge)
            shell(g,t);browser(g,t);transcript(g,t)
            scene.flush()
            crop=box(g.cam,t.split,WEB,t.width,PH)
            scene.window=pair(crop,(-60.,-60.,1980.,1140.),edge)
        field_vfx(scene,info)
        scene.window=REGION
        if edge<1.:
            nav(g.group(t.split,WEB),t.width)
            scene.flush()
        incoming=smooth(f,181.,194.)
        at_open=coast(f,182.,196.)
        if incoming>.0:
            q.sky(.0,.61,incoming)
            g=scene.draw.group(target,alpha=incoming)
            incoming_session=Session(cam=target,drawer=1.,navTitle=.0)
            shell(g,incoming_session)
            sidebar(g,1.,.0)
        if f<=183.:
            a=smooth(f,TITLE_IN,TITLE_IN+8.)
            if f<178.:
                message(q,INTRO,76.,alpha=a,offset=42.*(1.-snap(f,79.,96.)),ink=0x202534)
            else:
                x,y,z,cx,cy=word
                b=1.-smooth(f,178.,183.)
                pref=INTRO[:INTRO.index('C')]
                q.text(pref,x,y,z,'display',0x202534,b,TTRACK,None,None)
                q.text('Codex',cx,cy,z,'display',0x29292c,track=TTRACK)
                endx=x+q.press.width(INTRO[:-1],z,'display',TTRACK)+z*TTRACK
                q.text('.',endx,y,z,'display',0x202534,b,TTRACK,None,None)
        else:
            x,y,z,cx,cy=word
            q.text('Codex',cx,cy,z,'display',0x29292c,track=TTRACK)
        draw_vfx(scene,info)
        if edge<1.:
            x,y,size,i,a,_=t.cursor
            if a>0.:q.pointer(x,y,size,a=a)
            scene.flush()
        return
    establish(scene,f,target)

def establish(scene,f,target):
    # Lead from the product name to the real application and browser.
    u=ease(f,206.,246.,2.14)
    v=coast(f,226.,258.)
    cam=lenslock(target,FULL,u,TX,TY,-141.,34.)
    k=1.-snap(f,226.,253.)
    hot=coast(f,227.,260.)
    x,y=arc(point(cam,369.,124.),point(cam,1042.,224.),hot,.0,-43.)
    data=Session(cam=cam,drawer=k,history=1.-smooth(k,.08,.56),sky=.61+.116*v,phase=.23*v,
                 cursor=(x,y,59.,.0,smooth(f,231.,248.),False))
    desktop(scene,data)

class Start(Editing):
    def stage(self,t):intro(self,t*60.,self.variant)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=448)
    p.add_argument('--variant',type=int,default=0)
    p.add_argument('--key',default='start')
    p.add_argument('--frames',type=int,nargs='+')
    args=p.parse_args()
    lens=Start(args.width,1.3)
    lens.variant=args.variant
    if args.frames:frames=[args.frames]
    else:frames=[[0,17,29,39,54,62,69,75,79],[82,86,91,112,151,179,187,190,195],[205,207,211,216,220,225,230,236,255]]
    for i,seq in enumerate(frames):
        sheet(lens,[(str(k),[k/60.])for k in seq],args.key+str(i),kind='motion')

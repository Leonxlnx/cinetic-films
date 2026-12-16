"""Follow-up. A single measured move from the page to the existing composer."""
from touch import *
RETURN=2244.
FOCUS_START=(371.,267.)
TRAJECTORY=3
def toward_input(x,y):return (x+FOCUS_START[0],y+FOCUS_START[1])
def follow_input(source,target,k):
    if TRAJECTORY==0:return arc(source,target,k,-51.,57.)
    if TRAJECTORY==1:
        a=(source[0]-23.,source[1]-268.)
        b=(target[0]+134.,target[1]+126.)
    elif TRAJECTORY==2:
        a=(source[0]+23.,source[1]-289.)
        b=(target[0]+93.,target[1]+159.)
    elif TRAJECTORY==3:
        a=(source[0]-12.,source[1]-303.)
        b=(target[0]+29.,target[1]+215.)
    p=pair(source,a,k)
    q=pair(a,b,k)
    r=pair(b,target,k)
    return pair(pair(p,q,k),pair(q,r,k),k)
def beam_change(t):
    if TRAJECTORY==0:return coast(t,2387.,2391.)
    return coast(t,2393.,2397.)
DOCK=2305.
LIFT=2312.
ASK='Ask for follow-up changes'
TAPIN=2422.
CLOSE_UP=2441.
DROP=2486.
def app_again(scene,f):
    center,ym,w,z,r,top,wide=position_touch(RETURN)
    cam=FULL
    shot=ease(f,RETURN,DOCK,2.1)
    if shot>=1.:
        desktop(scene,Session(cam=cam,chat=6,sky=.723,phase=.23))
        return
    q=scene.ui
    zoom=mix(1.087,1.,shot)
    # The page's real outside edge leads, and its own mobile nav becomes desktop.
    cx,cy=arc((center,ym),point(cam,MX,MY),shot,61.,-21.)
    top=mix(.0,point(cam,CUT,WEB)[1],shot)
    height=mix(1080.,cam[2]*PH,shot)
    band=mix(w,cam[2]*PW,shot)
    scale=exp(mix(log(z),log(cam[2]),shot))
    width=band/scale
    x=cx-band*.5
    cam1=lenslock(fit(MX,MY,1.165,1390.,593.),cam,shot,CUT,WEB)
    state=Session(cam=cam1,chat=6,sky=.723,phase=.23,split=CUT)
    scene.clear()
    d=scene.draw
    q.sky(state.phase,state.sky)
    g=d.group(cam1)
    shell(g,state)
    browser(g,state)
    transcript(g,state)
    scene.keep('back')
    prior=scene.window
    # Carry the fully sampled desktop under the last instant of glass.
    if shot<.996:scene.clear()
    else:scene.window=(x,top,x+band,top+height)
    radius=width*282./PW
    info=pose(.0,scale*radius,cx,cy,rot=(.0,.0,8.),n=6,spin=-.31,focus=.253,shine=-2.,model=8,finish=4)
    scene.crystal(info)
    scene.window=prior
    nav(q.group(x,top,scale),width,1.)
    scene.flush()
    charge=1.-shot
    scene.optics(8,(cx,top+.5*height,band,height),(0.,0.,charge,shot),
                 (shot,28.*charge,.0,.0),(sin(pi*shot),.0,1.,.0),strength=1.-smooth(shot,.996,1.))
def read_focus(q):
    text=q.press.measure(ASK,16.7,'text',-.008)
    tw=text[0]
    x,y=150.+tw*.5,766.
    zoom=85./text[1]
    paper=max(268.,tw+62.)
    return (x,y),zoom,paper
def ask_look(q,f):
    (x,y),zoom,width=read_focus(q)
    z=coast(f,LIFT,2363.)
    lead=ease(f,2313.,2358.,1.984)
    end=fit(x,y,zoom,960.,507.)
    start=fit(x,y,FULL[2],*point(FULL,x,y))
    cam=lenslock(start,end,lead,x,y,-23.,-49.)
    limit=((689.-width)/374.)*snap(f,2320.,2369.)
    return cam,limit,lead
def last_active(scene,f,variant=0,beam=True):
    if f<RETURN:return portrait(scene,f,2 if f>=INSET else 0)
    if f<LIFT:return app_again(scene,f)
    q=scene.ui
    cam,limit,lead=ask_look(q,f)
    # Pull just the composer and keep the result above it in focus for a few frames.
    camera=lenslock(FULL,fit(MX,MY,1.571,1556.,193.),lead,MX,MY)
    state=Session(cam=camera,chat=6,sky=.723,phase=.23,showComposer=False)
    desktop(scene,state)
    scene.soften(coast(f,LIFT,2366.),rad=27.,fog=.23,wash=.061)
    ghost=1.-.071*coast(f,LIFT,2345.)
    session=Session(cam=cam,chat=6,collapse=limit,control=ghost,accent=lead)
    composer(scene.draw.group(cam),session)
    scene.flush()
    if f>2356. and beam:
        follow=coast(f,2359.,2416.)
        mx,my=point(cam,147.2,766.)
        pt=point(cam,231.,791.)
        x,y=follow_input(toward_input(*pt),(mx-27.,my+6.),follow)
        seen=1.-smooth(f,2426.,2437.)
        switch=beam_change(f)
        q.pointer(x,y,88.,False,.0,seen*(1.-switch))
        caret_indicator(q,x,y,83.-9.*punch(f,TAPIN,3.,6.),seen*switch)
        if f>TAPIN-.65:
            k=cam[2]
            q.tile(mx-.86*k,my-10.2*k,1.72*k,21.*k,.55*k,0x2783f8,smooth(f,TAPIN-1.,TAPIN+2.))
        scene.flush()
def study_return(scene,f):last_active(scene,f,scene.unit)
if __name__=='__main__':
    posebook(study_return,'again',[
       [2237,2244,2252,2263,2274,2284,2296,2305,2315],
       [2324,2333,2342,2351,2360,2371,2384,2402,2422]])

"""Package the two responsive parts in one .riv. Final signature in editorial Inter."""
from motion import *
import performance
import ui
import listening

@memo(1)
def texts():
    a=Type("Your animation",218,CX,CY)
    b=Type("Your animation and its logic",139,CX,CY)
    c=Type("ship in one .riv file.",191,CX,CY,490,-.021)
    h=Type("Rive",172,CX,CY,490,-.021)
    return a,b,c,h
def shape_path(f):
    v,x,y,h=performance.played(f)
    u=smooth(f,2073,2111)
    v=replace(v,bass=v.bass*(1-.66*u),highs=v.highs*(1-.88*u))
    # Inner lip follows the film's low edge rather than magnifying the input.
    a=points(v,-1)
    open_=smooth(f,2147,2192)
    lock=smooth(f,2268,2320)
    spread=smooth(f,2291,2324)
    start=mix(-440,-170,open_)-470*lock
    meet=1050+4*sin(2*pi*unit(f,2180,2271))
    end=mix(2470,meet,open_)
    end=mix(end,2420,lock)
    ux=a[12,0];vx=a[30,0]
    sx=(end-start)/(vx-ux)
    sy=mix(3.75,2.24,open_)+1.2*lock
    dx=end-vx*sx
    q0=a*h/960+np.array((x,y))
    q1=a*np.array((sx,sy))+np.array((dx,CY))
    # Control contour carries one exaggerated, asymmetric crease during the final join.
    q1[[26,27,28,29,30,31,32,33,34],0]+=np.array([49,99,66,34,0,-34,-66,-99,-49])*open_*(1-lock)
    a=mix(q0,q1,u)
    return v,a,lock
def hot(c,f,a,v,lock=0,stencil=None):
    p=rawpath(a)
    if stencil is not None:p=intersect(p,stencil)
    k=smooth(f,2073,2107)
    if k<1:
        v,x,y,h=performance.played(f)
        b=points(v,1)
        pc=rawpath(b)
        w=mix(h/960,2.9,k)
        with tx(c,x+1560*k,y,w):
            railshade(c,b,pc,v,1,TONE[0])
        b=points(v,-1)
        # Affine reconstruction is exact until the first outward push.
        sx=(a[30,0]-a[12,0])/(b[30,0]-b[12,0])
        sy=(a[24,1]-a[0,1])/(b[24,1]-b[0,1])
        x0=a[30,0]-sx*b[30,0]
        precise=(a-np.array((x0,y)))/np.array((sx,sy))
        with tx(c,x0,y,sx,sy):
            railshade(c,precise,rawpath(precise),v,-1,TONE[0])
    if k<.0005:return
    g=linear((210,-50),(1347,1150),['#FFE79E','#FFAB2D','#FF6925','#F24240'],[0,.21,.6,1])
    fill(c,p,g,k)
    # Inside edge of a mutating contour is the new editorial ground.
    for i,r in enumerate((.76,.52,.33,.13)):
        u=.044*i+.077*sin(f*.023+i*.88)
        cut=sect(a,r+u*(1-r)+.19*v.highs)
        g=linear((270*i+201,-38),(590*i+91,1112),
            [('#FFA22C','#FFDD86','#FFE7AA','#FFBA37')[i],('#FF6E36','#FF9740','#FFA72A','#FF8438')[i],'#FE3F43','#EB0E5C'],
             [0,.28+.073*i,.83,1])
        patch=slice_(np.r_[cut,a[25:]])
        if stencil is not None:patch=intersect(patch,stencil)
        fill(c,patch,g,k)
def path_u(pm,t):
    length=pm.getLength()
    q=pm.getPosTan(length*sat(t))
    x,y=q[0];u,v=q[1]
    return x,y,atan2(v,u)*180/pi
def program_edge(c,f,v):
    """The actual raised side becomes a single downward state-machine edge."""
    if not 2154<f<2324:return
    appear=s(f,2154,2197)
    lock=smooth(f,2272,2324)
    x=1830+633*(1-appear)+1128*lock
    reach=446+76*v.bass
    limit=389-118*v.highs+15*lock
    p=sk.Path()
    p.moveTo(x-reach,CY-limit)
    p.cubicTo(x-116,CY-limit,x,CY-limit*.87,x,CY)
    p.cubicTo(x,CY+limit*.86,x-116,CY+limit,x-reach,CY+limit)
    phase=s(f,2172,2244)
    a=appear*(1-lock)
    fill(c,p,'#236B9E',a,4)
    pm=sk.PathMeasure(p,False)
    right=sk.Path()
    pm.getSegment(0,pm.getLength()*max(.001,phase),right,True)
    fill(c,right,'#5EC3FF',a,6)
    for i in [0,1]:
        X,Y,rot=path_u(pm,i)
        t=appear*(1-s(f,2220,2238)) if i==0 else s(f,2237,2244)
        w=148
        panel=rect(X-w,Y-44,w,88,5)
        fill(c,panel,color('#212122',ui.SELECT,t),a)
        fill(c,panel,color('#5D5E61','#49AEFD',t),a,3)
        z=Voice(play=i,skin=0)
        with tx(c,X-w/2+(3 if not i else 0),Y,54/960):
            if not i:
                fill(c,triangle(1),PAPER,a)
            else:
                for side in (-1,1):fill(c,folds(z,side),PAPER,a)
    X,Y,rot=path_u(pm,mix(.12,.86,phase))
    with tx(c,X,Y,1,1,rot):
        dot(c,0,0,25,'#2675B1',a)
        fill(c,poly([(-4,-9),(6,0),(-4,9)],False),PAPER,a,3)
def copy(c,f,a):
    if not 2088<f<2316:return
    first,line,ship,end=texts()
    n=smooth(f,2147,2192)
    t=smooth(f,2269,2314)
    p=first.p
    goal=line.part('Your animation')
    x,y=middle(goal)
    sc=mix(1,line.em/first.em,n)
    mv=mix(CX,x,n)+t*168
    my=mix(CY,y,n)-t*324
    left=centered(p,mv,my,sc)
    hold=s(f,2090,2104)*(1-s(f,2288,2309))
    dx=bounds(left)[2]-bounds(goal)[2]+63*(1-n)-153*t
    right=mapxy(line.part('and its'),dx,460*t)
    lg=mapxy(line.part('logic'),dx+15*(1-n),460*t)
    m=rawpath(a)
    for inside in [True,False]:
        y0=min(my,540+460*t)-132
        y1=max(my+108,540+460*t)+117
        with win(c,0,y0,W,y1-y0),masked(c,m,not inside):
            u=out(f,2088,2125,2.5)
            stretch(c,left,INK if inside else WHITE,mv,my,.93+.07*u,.94+.06*u,dy=(1-u)*108,a=hold)
            if f>2168:
                alpha=s(f,2168,2188)*(1-s(f,2282,2304))
                fill(c,right,INK if inside else PAPER,alpha)
                if f>2174:
                    alpha=s(f,2174,2194)*(1-s(f,2282,2304))
                    g='#04548A' if inside else color(PAPER,'#59BEFF',s(f,2197,2216))
                    fill(c,lg,g,alpha)
def pairing(c,f):
    field(c,INK)
    v,a,lock=shape_path(f)
    program_edge(c,f,v)
    hot(c,f,a,v,lock)
    copy(c,f,a)
def impression(c,f,run,alpha=1,shape=None):
    """The crease in the animated surface stays inside the lowercase extension."""
    p=run.part('.riv') if shape is None else shape
    l,t,r,b=bounds(p)
    g=linear((l+20,t-2),(r+2,b+21),['#F98925','#FE6925','#F93332','#C00A53'],[0,.21,.56,1])
    fill(c,p,g,alpha)
    if alpha<.01:return
    q=smooth(f,2340,2467)
    low,high=feed(f)
    # The moving form changes the material through a stationary stencil.
    u=(r-l)
    lead=mix(l-u*.2,r+u*.44,q)+16*(low-.4)
    if lead<l-28:return
    glow=linear((l,492),(r,598),['#ED3442','#F91454','#8B1048'])
    mask=front(lead,52,phase=high)
    with masked(c,p):
        fill(c,mask,glow,alpha)
        with masked(c,front(lead-36,61,phase=high)):fill(c,p,g,alpha)
def packed(c,f):
    """Pass the full two-color field through the shared stem of .riv."""
    first,whole,sentence,end=texts()
    begin=2295
    k=smooth(f,begin,2350)
    if k<=0:
        pairing(c,f)
        return
    field(c,PAPER)
    aperture=sentence.part('.riv')
    body=sentence.part('r')
    l,_,_,bottom=bounds(body)
    anchor_x=l+9.3
    anchor_y=bottom-38
    # Inverse camera, with easy lift-off and exact registration at the end.
    z=exp((1-k)*math.log(132))
    x=mix(CX,anchor_x,k)-anchor_x*z
    y=mix(CY,anchor_y,k)-anchor_y*z
    screen=mapxy(aperture,x,y,z)
    if z>110:pairing(c,f)
    elif f<2309:
        with masked(c,screen):pairing(c,f)
    elif f<2342:
        v,a,lock=shape_path(f)
        hot(c,f,a,v,lock,screen)
    with tx(c,x,y,z):
        if f>2318:impression(c,f,sentence,s(f,2318,2342))
    t=out(f,2330,2361,2.4)
    a=s(f,2330,2345)
    if a>.001:
        r=s(f,2339,2353)
        lead=bounds(screen)
        x0=lead[0]-bounds(aperture)[0]-97*(1-t)
        x1=lead[2]-bounds(aperture)[2]+72*(1-t)
        sentence.draw(c,INK,a,part='ship in one',dx=x0)
        sentence.draw(c,INK,r,part='file.',dx=x1)
def pulse(c,f,line):
    """The warm material reappears inside the extension on the final chord."""
    impression(c,f,line)
    t=s(f,2495,2518)
    if t<.001:return
    p=line.part('.riv')
    l,top,r,b=bounds(p)
    lead=mix(l+74,r+57,smooth(f,2500,2577))
    main=linear((1192,424),(1266,630),['#FFA72D','#FF6227','#F1094A','#971345'],[0,.34,.7,1])
    fill(c,p,main,t)
    with masked(c,p):
        for i,col in enumerate((['#FFB52D','#FF5630','#DF2947'],['#FFD16C','#FF3635','#CE1250'],
                                ['#FF963A','#EB3044','#9B0D49'])):
            x=lead-32*i
            part=front(x,38+i*5,phase=cos(.041*(f-2519)))
            ramp=linear((1192+25*i,432),(1250+6*i,613),col,[0,.36+.07*i,1])
            fill(c,part,ramp,t*(.78-i*.04))
def lockup(f,line,mark):
    """Register i/v as a pair through the entire change of case."""
    label=line.part('.riv')
    ex,ey=middle(label)
    px,py=middle(line.part('iv'))
    x,y=middle(mark.part('iv'))
    landing=421/mark.w*mark.em/line.em
    # The long sentence opens slots around .riv, then springs in on the
    # last chord. Until that release all glyphs share one baseline.
    held=1+.184*smooth(f,2362,2432)-.213*smooth(f,2432,2486)
    throw=smooth(f,2491,2519)
    z=mix(held,3.76,throw)
    if f>2519:z=mix(3.76,landing,out(f,2519,STILL,1.63))
    transform=z*line.em/mark.em
    settle=smooth(f,2542,2583)
    labx=mix(ex,930,throw)
    laby=mix(ey+(line.base-ey)*(1-held),CY,throw)
    ax=mix(labx+(px-ex)*z,CX+(x-mark.cx)*transform,settle)
    ay=mix(laby+(py-ey)*z,CY+(y-mark.cy)*transform,settle)
    original=(ax-px*z,ay-py*z,z)
    final=(ax-x*transform,ay-y*transform,transform)
    return original,final
def title(c,f):
    """Let the extension carry the downbeat. Aim the last edge at the name."""
    _,_,line,mark=texts()
    if f>=STILL:
        field(c,INK)
        signature(c,421)
        return
    original,final=lockup(f,line,mark)
    if listening.active(f):
        listening.draw(c,f,line,original,impression)
        return
    t=smooth(f,2555,2595)
    if t<1:
        field(c,PAPER)
        if f<=2515:
            dx,dy,z=original
            l,_,r,_=bounds(line.part('.riv'))
            spread=smooth(f,2493,2515)
            a=1-s(f,2497,2512)
            line.draw(c,INK,a,part='ship in one',dx=dx+l*(z-1)-442*spread)
            line.draw(c,INK,a,part='file.',dx=dx+r*(z-1)+488*spread)
        with tx(c,*original):pulse(c,f,line)
    if t>.00001:
        if t>=1:
            field(c,INK)
            fill(c,mapxy(mark.p,*final),WHITE)
        else:
            edge=front(mix(-491,2391,t),143)
            fill(c,edge,INK)
            with win(c,246,272,1492,536),masked(c,edge):
                with tx(c,*final):
                    mark.draw(c,WHITE)
def show(c,f):
    if f<2073:performance.show(c,f)
    elif f<2295:pairing(c,f)
    elif f<2362:packed(c,f)
    else:title(c,f)

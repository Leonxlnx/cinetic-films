"""Alternate pacing in a compact conversation, in 60 fps layout frames."""
from overture import *

CAP=(241.,277.,327.,379.)
Y1=((218.,593.),(241.,568.,-.42),(253.,562.,-.83),(266.,438.,-17.5),
    (277.,335.,-.91),(299.,324.,-.49),(314.,273.,-8.9),(327.,188.,-1.15),
    (347.,176.,-.56),(361.,149.,-4.43),(379.,43.,-1.03),(405.,27.,-.28))
X1=((199.,335.,-.9),(241.,315.,-.36),(255.,297.,-3.35),(277.,186.,-.93),
    (298.,178.,.18),(327.,219.,1.05),(348.,231.,.59),(379.,287.,1.37),
    (405.,302.))
Y2=((220.,611.),(241.,568.,-1.1),(251.,558.,-1.6),(267.,381.,-11.),
    (277.,335.,-.43),(299.,328.,-.31),(317.,239.,-10.),(327.,188.,-.43),
    (353.,178.,-.43),(369.,108.,-9.),(379.,43.,-1.31),(398.,35.,-.06),(405.,35.))
X2=((221.,291.),(242.,274.,-1.6),(277.,202.,-.6),(290.,200.),(327.,226.,1.4),
    (379.,286.,.3),(405.,296.))

def axis(u,choice):
    if choice==0:return thread_x(u),field_base(u)
    if choice==1:return curve(u,*X1),curve(u,*Y1)
    if choice==2:return curve(u,*X2),curve(u,*Y2)
    if choice==3:return curve(u,*X2),field_base(u)
    raise ValueError(choice)

def row_loc(u,i,choice):
    a=rail(u,i)
    if choice==0:return a
    x,y=axis(u,choice)
    q=smooth(u,198.,243.)
    dx=(x-thread_x(u))*q
    dy=(y-field_base(u))*q
    return a.moved(dx,dy)

def chosen(u,i,choice):
    if choice in (0,1):return focus_value(u,i)
    p=row_loc(u,i,choice)
    if choice==2:
        amount=1.-smooth(abs(p.y-568.),46.,163.)
    else:
        start=(211.,251.,304.,355.)[i]
        end=(253.,306.,358.,405.)[i]
        amount=smooth(u,start,start+19.)*(1.-smooth(u,end,end+20.) if i<3 else 1.)
    return interp(focus_value(u,i),amount,smooth(u,206.,236.))

def brightness(u,i,choice):
    f=chosen(u,i,choice)
    base=interp(.71,f,smooth(u,206.,246.))
    alpha=interp(1.,.50+.50*f,smooth(u,214.,246.))
    if choice==2:alpha=interp(alpha,.57+.43*f,smooth(u,215.,244.))
    if choice==3:alpha=interp(alpha,.42+.58*f,smooth(u,213.,240.))
    return base,alpha

def headers(pg,t,choice):
    if choice==0:
        rail_header(pg,t)
        response_rule(pg,t)
        return
    if 222.<t<280.:
        def where(u):
            x,y=axis(u,choice)
            fade=smooth(u,222.,241.)*(1.-smooth(u,252.,273.))
            return Motion(x-9.,y-355.+55.*(1.-fade),2.12,fade)
        def draw(plate):
            plate.label('Thread',0.,18.,31.9,'sender',CHAT)
            plate.label('#launch',0.,56.,20.,'message',MEDIUM)
            for s in (-1,1):
                plate.rule(599.,23+s*11.7,623.,23-s*11.7,MEDIUM,3.54)
            plate.rule(0.,87.,620.,87.,0x39393c,1.9,square=True)
        travel(pg,t,where,draw,(-3.,-17.,630.,90.),.34)
    if 149.<t<380.:
        def pose(u):
            k=soft(u,207.,245.)
            dx,dy=axis(u,choice)
            return Motion(interp(215.,dx,k),interp(680.,dy+105.,k),interp(2.4,2.13,k),
                          smooth(u,150.,175.)*(1.-smooth(u,346.,379.)))
        def draw(b):
            label=b.label('3 replies',0.,8.1,20.,'message',MEDIUM)
            lo=label.ink[2]+18.
            end=interp(lo,618.,finish(t,161.,206.,2.85))
            if end>lo:b.rule(lo,1.,end,1.,0x535357,1.38)
        travel(pg,t,pose,draw,(-2.,-14.,628.,19.),.32)

def test(pg,t,choice):
    pg.clear(BLACK)
    for i,item in enumerate(HISTORY):
        if t<TOP[i]:continue
        color,_=brightness(t,i,choice)
        def place(u):
            a=row_loc(u,i,choice)
            return replace(a,opacity=a.opacity*brightness(u,i,choice)[1])
        compact_live(pg,t,item,place,.34,focus=color)
    headers(pg,t,choice)
    opening_copy(pg,t)

def accounts(choice):
    def instant(t,i):
        run=compact_parts(HISTORY[i])[2]
        x,y=row_loc(t,i,choice).map(*run.anchor())
        bright,alpha=brightness(t,i,choice)
        visible=(.54+.46*bright)*alpha
        return x,y,visible
    print('Thread',choice)
    for i,peak in enumerate(CAP):
        x,y,v=instant(peak,i)
        pts=np.arange(211.,405.,.25)
        poses=np.array([instant(t,i) for t in pts])
        good=pts[(np.abs(poses[:,1]-540.)<64.)&(poses[:,2]>.75)]
        speed=np.diff(poses[:,:2],axis=0)*4.
        print(i,round(x,1),round(y,1),round(v,3),'readable',good[0],good[-1],
              'max speed',round(float(np.linalg.norm(speed,axis=1).max()),1))
    u=np.arange(244.,405.01,.125)
    pts=np.array([axis(t,choice) for t in u])
    d=np.diff(pts,axis=0)*8.
    speed=np.linalg.norm(d,axis=1)
    print('still',round(float((speed<.1).sum())/8.,1),'active',round(float((speed>1.).sum())/8.,1),
          'fast',round(float((speed>9.).sum())/8.,1),'backtracking',round(float(np.max(d[:,1])),2))
    print('seams',np.round(np.array([axis(t,choice) for t in (241.,277.,327.,379.,405.)]),1).tolist())

def report():
    for k in range(4):accounts(k)

def board():
    times=(253.,268.,316.,369.,396.)
    codes=[chr(65+i)+'  %.2f'%(t/60.) for i in range(4) for t in times]
    def pose(pg,i):test(pg,times[i%len(times)],i//len(times))
    sheet('proof/opening-rail.jpg',pose,codes,len(times),334)

PLANS=(
    (2.76,234.,145.),
    (2.76,213.,123.),
    (2.56,208.,128.),
    (2.48,195.,136.),
)

def new_axis(t,option):
    k,g,p=PLANS[option]
    h=568.-g
    j=h-p
    l=j-p
    y=curve(t,(220.,604.),(241.,568.,-.81),(252.,561.,-1.23),
            (266.,h+.21*g,-10.65),(277.,h,-.72),(298.,h-8.,-.37),
            (314.,h-.37*p,-.055*p),(327.,j,-.74),(349.,j-9.,-.31),
            (365.,j-.42*p,-.061*p),(379.,l,-.72),(405.,l-8.))
    x=curve(t,*X2)+(2.76-k)*270.
    return x,y

def new_position(t,i,option):
    x,y=new_axis(t,option)
    k,g,p=PLANS[option]
    end=Motion(x,y+(0.,g,g+p,g+2.*p)[i],k)
    if t>=243.:return end
    prog=smooth(t,198.,243.)
    a=rail(t,i)
    old=Motion(thread_x(t),field_base(t)+PAD[i],2.76)
    return Motion(a.x+(end.x-old.x)*prog,a.y+(end.y-old.y)*prog,
                  a.k+(end.k-old.k)*prog,a.opacity)

def new_header(pg,t,option):
    if 222.<t<280.:
        def where(u):
            x,y=new_axis(u,option)
            fade=smooth(u,222.,241.)*(1.-smooth(u,252.,273.))
            return Motion(x-9.,y-355.+55.*(1.-fade),2.12,fade)
        def draw(plate):
            plate.label('Thread',0.,18.,31.9,'sender',CHAT)
            plate.label('#launch',0.,56.,21.75,'message',MEDIUM)
            for s in (-1,1):
                plate.rule(599.,23+s*11.7,623.,23-s*11.7,MEDIUM,3.54)
            plate.rule(0.,87.,620.,87.,0x39393c,1.9,square=True)
        travel(pg,t,where,draw,(-3.,-17.,630.,90.),.34)
    if 149.<t<380.:
        def pose(u):
            k=soft(u,207.,245.)
            dx,dy=new_axis(u,option)
            gap=PLANS[option][1]
            return Motion(interp(215.,dx,k),interp(680.,dy+.41*gap,k),interp(2.4,2.13,k),
                          smooth(u,150.,175.)*(1.-smooth(u,346.,379.)))
        def draw(b):
            label=b.label('3 replies',0.,8.1,20.,'message',MEDIUM)
            lo=label.ink[2]+18.
            end=interp(lo,618.,finish(t,161.,206.,2.85))
            if end>lo:b.rule(lo,1.,end,1.,0x535357,1.38)
        travel(pg,t,pose,draw,(-2.,-14.,628.,19.),.32)

def new_test(pg,t,option):
    pg.clear(BLACK)
    for i,item in enumerate(HISTORY):
        if t<TOP[i]:continue
        color,_=brightness(t,i,3)
        def place(u):
            a=new_position(u,i,option)
            return replace(a,opacity=a.opacity*brightness(u,i,3)[1])
        compact_live(pg,t,item,place,.34,focus=color)
    new_header(pg,t,option)
    opening_copy(pg,t)

def crop_board():
    times=(241.,277.,327.,379.)
    codes=[chr(65+i)+'  %.2f'%(t/60.) for i in range(4) for t in times]
    def pose(pg,i):new_test(pg,times[i%len(times)],i//len(times))
    sheet('proof/opening-layout.jpg',pose,codes,len(times),374)

def geometric():
    for j,plan in enumerate(PLANS):
        pts=np.arange(243.,405.01,.125)
        samples=np.array([new_axis(t,j) for t in pts])
        velocity=np.diff(samples,axis=0)*8.
        upper=min(new_position(t,0,j).box(compact_parts(HISTORY[0])[-1].ink)[1] for t in pts)
        lower=max(new_position(t,3,j).box(compact_parts(HISTORY[3])[-1].ink)[3] for t in pts)
        print(chr(65+j),'plan',plan,'peak reverse',round(float(np.max(velocity[:,1])),2),
              'max speed',round(float(np.linalg.norm(velocity,axis=1).max()),2),
              'top bottom',np.round([upper,lower],1))
        for i,t in enumerate(CAP):
            b=new_position(t,i,j).box(compact_parts(HISTORY[i])[-1].ink)
            print(HISTORY[i].body,np.round(b),np.round((b[0]+b[2])*.5))

if __name__=='__main__':
    guard.budget(P,10)
    for cmd in sys.argv[1:]:globals()[cmd]()

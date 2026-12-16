"""The active cycle’s three end points become the open pull request. Its downstroke is the L in Link."""
from chart import *
import cycle
LINK=title('Link your',232.,X,419.,base=True)
TARGET=title('GitHub pull request.',152.,X,648.,base=True)
EL=LINK.select('L')
END=LINK.select('ink')
YOUR=LINK.select('your')
INTEGRATION,TASK,HANDLE=[TARGET.select(w) for w in ('GitHub','pull','request.')]
SHEET=0xFFF2F3F9
CALL=0xFF4654AE
DEEP=0xFF171823
WARP=Plot(1.,1.)
TRACKS=[WARP.curve(i)[0] for i in range(3)]
ORIGIN=[WARP.chart_point(i) for i in range(3)]
LOCAL_W=644.
BASE=(.255,.264)
ARM=((-.255,-.264),(-.255,.264),(.255,.264))
TERMINAL=((539.05,261.88),(539.05,408.78),(620.93,408.78))
DARK_LINK=(IRIS,WHITE,WHITE)
PALE_LINK=(CALL,DEEP,DEEP)
def fork_geometry(f):
 # The chart, open branch and actual glyph share their three terminal contacts.
 travel=ease(f,1198.,1224.)
 zoom=mix(1.,3.38,travel)
 scale=mix(LOCAL_W,311.5,ease(f,1243.,1272.))
 u=ease(f,1214.,1240.)
 wheel=sin(pi*u)
 x=mix(X,618.25,ease(f,1245.,1274.))
 y=mix(Y,335.5,ease(f,1245.,1274.))
 close=ease(f,1259.,1278.)
 nodes=[]
 for i,origin in enumerate(ORIGIN):
  xx=mix(origin[0],X,travel)
  yy=(origin[1]-668.8)*zoom+mix(668.8,546.,travel)
  a,b=ARM[i]
  point=lerps((xx,yy),(x+a*scale,y+b*scale),u)
  point=(point[0]+(-35.,-59.,69.)[i]*wheel,point[1]+(0.,6.,41.)[i]*wheel)
  nodes.append(lerps(point,TERMINAL[i],close))
 return nodes,zoom,travel,u,close,scale
def paper(d,f):
 p=ease(f,1206.,1240.)
 if p<.001:return
 if p>.999:d.field(SHEET);return
 e=mix(-1280.,1240.,p)
 power=sin(pi*p)
 # Ivory arrives along the same 45-degree plane used by Linear’s three cuts.
 with d.cut(section(-1700.,e)):
  d.field(SHEET)
  tint=grad(loc(e-403.,0.),loc(e,0.),(0.,alpha(CALL,0.)),(.75,alpha(CALL,.13)),(1.,alpha(CALL,.21)))
  d.field(tint,power)
 acetate(d,e,power*.57,45.,580.,mix(-560.,582.,p),CALL,-1.,DEEP)

def former(d,f):
 a=1.-ease(f,1194.,1209.)
 if a<.002:return
 d.box(LEFT,0.,1.7,H,UI_EDGE,a=a)
 WARP.bands(d,.72*a)
 WARP.ideal(d,.91*a)
 WARP.captions(d,a)
 dashboard(d,f,a,1.,1.)
 cycle.small_setting(d,f,a,1.)
 with d.pose(0.,-50.*(1.-a)):
  cycle.headline(d,f,a)
def strands(d,f,nodes,zoom,travel):
 # Keep the original cubic graph at every instant. A receding window shortens its visible length.
 fade=1.-smooth(f,1222.,1233.)
 if fade<.001:return
 for i in range(3):
  origin=ORIGIN[i]
  x,y=nodes[i]
  u=ease(f,1203.+i*2.7,1227.+i*2.7)
  p=TRACKS[i]
  length=(1.-u)*1517.
  after=(1.-smooth(f,1196.,1210.))*340. if i==0 else .13
  fill=1.-smooth(f,1194.,1209.)
  if length<.1:continue
  # The left-hand tail becomes a softer edge only for the last part of the unthreading motion.
  cap=max(.1,min(length*.35,74.*u))
  col=color(RATES[i],CALL,smooth(f,1211.,1232.))
  sh=grad((x-length,y),(x-length+cap,y),alpha(col,0.),col)
  path=movepath(p,x-zoom*origin[0],y-zoom*origin[1],zoom)
  # Never draw an incoming graph inside a hollow node.
  inner=smooth(f,1214.,1234.)*49.
  if length+after<=inner:continue
  with d.cut((x-length,-340.,x+after-inner,1410.)):
   if fill>.002:
    fillp=sk.Path(path)
    x0=x+(WARP.u-origin[0])*zoom
    y0=y+(WARP.v-origin[1])*zoom
    finx=x+(WARP.r-origin[0])*zoom if i==0 else x
    fillp.lineTo(finx,y0);fillp.lineTo(x0,y0);fillp.close()
    shader=grad((x,y),(x,y0),(0.,alpha(col,(.047,.096,.073)[i])),(.87,alpha(col,.004)),(1.,alpha(col,0.)))
    d.path(fillp,shader,fill)
   d.path(path,sh,fade,w=3.5*zoom,cap=False)

def edge(d,a,b,size,clr,u=1.,startgap=0.,endgap=0.):
 if u<.01:return
 dx=b[0]-a[0];dy=b[1]-a[1]
 length=max(.001,hypot(dx,dy))
 begin=min(.96,startgap/length);end=max(begin,1.-endgap/length)
 p=lerps(a,b,begin)
 q=lerps(a,b,mix(begin,end,u))
 d.line(*p,*q,clr,size,1.,cap=False)
def hook(d,f,nodes,scale,col,weight,phase):
 if phase<.045:return
 a,b,c=nodes
 h=max(3.,c[1]-a[1]-.082*scale)
 bend=.136*scale
 t=phase
 top=c[1]-.082*scale-t*h
 corner=min(bend,.63*t*h)
 innx=min(c[0]-.262*scale,c[0]-bend)
 end=mix(c[0]-corner,innx,smooth(t,.54,1.))
 path=sk.Path()
 path.moveTo(c[0],c[1]-.108*scale)
 path.lineTo(c[0],top+corner)
 path.quadTo(c[0],top,c[0]-corner,top)
 path.lineTo(end,top)
 d.path(path,col,smooth(phase,.045,.30),w=weight)
 arrow=scale*.125*smooth(t,.54,.94)
 if arrow>.2:d.path(linepath((end+arrow,top-arrow),(end,top),(end+arrow,top+arrow)),col,1.,w=weight)
def contact(d,x,y,w,h,corner,hole,clr,opacity=1.):
 if min(w,h)<.1:return
 p=pathrect(x-.5*w,y-.5*h,w,h,min(w*.5,h*.5,corner))
 if hole>.15:
  p.setFillType(sk.PathFillType.kEvenOdd)
  p.addCircle(x,y,hole)
 d.path(p,clr,opacity)
def pressed(f):
 # At full scale a quiet 45-degree swath of light catches the three points in succession.
 p=between(f,1231.,1240.,1252.,1263.)
 if p<.001:return CALL
 u=mix(-610.,655.,smooth(f,1231.,1263.))
 stops=((0.,CALL),(.28,0xFF485CBA),(.45,0xFF6D82D2),(.492,0xFF8790E2),
        (.505,0xFFBCC7FF),(.54,0xFF7984DC),(.64,0xFF5265C3),(.82,0xFF3B4B9D),(1.,CALL))
 return grad(loc(u-410.,0.),loc(u+410.,0.),*[(t,color(CALL,c,p*.9)) for t,c in stops])
def shape_stage(d,f):
 nodes,zoom,travel,u,close,scale=fork_geometry(f)
 if f<1234.:strands(d,f,nodes,zoom,travel)
 onset=out(f,1223.,1240.,2.55)
 col=pressed(f)
 sw=mix(scale*.087,23.28,close)
 lower=mix(sw,20.44,close)
 inner=.058*scale*u*(1.-smooth(close,.0,.54))
 a,b,c=nodes
 edge(d,a,b,sw,col,onset,inner*1.25,inner*1.25)
 if close>.002:edge(d,b,c,lower,col,close,inner*1.18,inner*1.18)
 hook(d,f,nodes,scale,col,sw,out(f,1226.,1242.,2.3)*(1.-ease(f,1251.,1268.)))
 for i,(x,y) in enumerate(nodes):
  exposure=smooth(f,1196.,1207.) if i==0 else 1.
  radius=mix(7.3*zoom,.139*scale,u)*exposure
  width=mix(radius*2.,23.28 if i<2 else 20.44,close)
  height=mix(radius*2.,23.28 if i==0 else 20.44,close)
  corner=width*.5*(1.-smooth(close,.38,1.))+.07
  tint=color(RATES[i],CALL,smooth(f,1212.,1232.)) if f<1232. else col
  contact(d,x,y,width,height,corner,inner,tint)
def aperture(d,ink,f,start,stop,col,from_left=True,delta=132.,split=0.):
 p=out(f,start,stop,2.7)
 if p<.001:return
 if p>.999:d.text(ink,col);return
 l,t,r,b=ink.ink
 if from_left:
  with d.cut((l-6.,t-12.,r+6.,b+9.)):
   with d.pose(-delta*(1.-p),0.):d.text(ink,col,smooth(p,.07,.63))
 else:
  with d.cut((l-10.,t-7.,r+7.,b+2.)):
   with d.pose(0.,delta*(1.-p)):d.text(ink,col,smooth(p,.07,.63))

def forward(d,ink,f,start,stop,col):
 p=out(f,start,stop,2.38)
 if p<.001:return
 if p>.999:d.text(ink,col);return
 l,t,r,b=ink.ink
 w=r-l
 nose=mix(l-63.,r+77.,p)
 field=grad((nose-154.,b-37.),(nose+16.,b-52.),
             (0.,col),(.58,col),(.765,color(col,AZURE,.38)),(1.,alpha(col,0.)))
 with d.pose(-18.*(1.-p),0.):
  d.text(ink,field,p**.2)
def first_line(d,f,palette=PALE_LINK):
 if f>=1278.:d.text(EL,palette[0])
 forward(d,END,f,1273.,1289.,palette[0])
 forward(d,YOUR,f,1283.,1300.,palette[1])
def second_line(d,f,c=DEEP):
 for idx,part in enumerate((INTEGRATION,TASK,HANDLE)):
  n=1291.+idx*7.
  aperture(d,part,f,n,n+19.,c,False,178.)
def message(d,f):
 first_line(d,f)
 second_line(d,f)
def scene(d,f):
 if f<1194.:cycle.scene(d,f);return
 d.field(UI_BG)
 if f<1209.:former(d,f)
 paper(d,f)
 if f<1278.:shape_stage(d,f)
 if f>=1272.:message(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 1266.)
 d.save('branch.png')

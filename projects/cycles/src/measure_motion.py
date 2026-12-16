"""Analytical spacing and motion profiles for the high-risk joins. No rendering."""
from ink import *
import opening as o,triage as t,merge as m,cycle as v,branch as b,link as l,rules as u,commit as c,intercom as i,hinge as h,news as n,reply as r
def put(q,x,y,z=1.,anchor=None):
 ax,ay=q.anchor() if anchor is None else anchor
 a,b,e,g=q.ink
 return (x+z*(a-ax),y+z*(b-ay),x+z*(e-ax),y+z*(g-ay))
def typebox(q,place,height):
 x,y,size=place
 return put(q,x,y,size/height,(q.anchor()[0],q.baseline))
def delta(a,b):
 x,y,L,T=a
 a,b,R,B=b
 return max((a-L,x-R,b-T,y-B))
def pad(x,y,r):
 return x-r,y-r,x+r,y+r
def gap(a,b):
 return max(a[0]-b[2],b[0]-a[2])
def merge(f):
 left,center,right=c.layout(f)
 first=typebox(c.LEAD,left,159.)
 last=typebox(c.TAIL,right,128.)
 word=typebox(c.CENTER,center,234.)
 return min(delta(first,word),delta(word,last)),first,word,last
def choice(f):
 p=ease(f,501.,523.)
 x0=mix(X,t.YOU.anchor()[0],p)
 y0=mix(193.,t.YOU.anchor()[1],p)
 size=1.54-.54*p
 y1=(1.-out(f,518.,537.,3.))*136.
 word=put(t.YOU,x0,y0,size)
 limit=word[2]+6.
 left=max(limit,t.WHICH.ink[0]-10.)
 other=t.WHICH.ink
 r=(max(left,other[0]),other[1]+y1,other[2],other[3]+y1)
 return delta(word,r),word,r
def opening(f):
 nx,ny=o.NUM.anchor()
 shift=ease(f,9.,32.)
 up=ease(f,22.,43.)
 s=(mix(259./164.,1.,shift)-.105*up)
 top=Y-223.*up
 x=X+(nx-X)*s*shift
 left=x+(o.NUM.ink[2]-nx+max(19.,(o.PEOPLE.ink[0]-o.NUM.ink[2])*shift))*s
 front=out(f,13.,31.,2.33)
 reveal=s*(.48+.52*shift)
 last=put(o.PEOPLE,left+21.*(1.-front),top+(o.PEOPLE.baseline-ny)*s,reveal,(o.PEOPLE.ink[0],o.PEOPLE.baseline))
 first=put(o.NUM,x,top,s)
 return min(gap(first,last),first[0],W-last[2]),first,last
def slide(f):
 rise=ease(f,1807.,1844.)
 ahead=ease(f,1801.,1834.)
 check_x=mix(c.STATUS_X,c.CHECK_X,rise)
 check_y=mix(c.STATUS_Y,603.,rise)
 diameter=mix(54.+11.*crest(f,1784.,1796.,1809.),205.,rise)*.87
 done_x,done_y=lerps(c.NEW_BADGE.anchor(),c.ANNOUNCE.anchor(),rise)
 s=mix((c.NEW_BADGE.ink[2]-c.NEW_BADGE.ink[0])/(c.ANNOUNCE.ink[2]-c.ANNOUNCE.ink[0]),1.,rise)
 word=put(c.ANNOUNCE,done_x,done_y,s)
 circle=pad(check_x,check_y,diameter*.5)
 x,y0=lerps(l.INDEX.anchor(),c.REPORT_KEY.anchor(),ahead)
 y0=mix(c.STATUS_Y,c.REPORT_KEY.anchor()[1],ease(f,1799.,1821.))
 sz=mix(1.,(c.REPORT_KEY.ink[2]-c.REPORT_KEY.ink[0])/(l.INDEX.ink[2]-l.INDEX.ink[0]),ahead)
 code=put(l.INDEX,x,y0,sz)
 return min(delta(code,circle),delta(word,circle),delta(code,word)),code,circle,word
def active(f):
 u=ease(f,1869.,1899.)
 dx=mix(i.FROM_X,i.TRACK_X+29.,u)
 dy=mix(i.FROM_Y,i.TRACK_Y,u)+86.*sin(pi*u)
 radius=mix(205.*.435,32.,u)
 y=i.TRACK_Y+(1.-out(f,1892.,1906.,2.8))*59.
 line=label('An issue is completed',57.,254.,y,weight=451)
 return delta(pad(dx,dy,radius),line.ink),pad(dx,dy,radius),line.ink
def sending(f):
 q=ease(f,2258.,2288.)
 rise=ease(f,2272.,2299.)
 x=mix(X,n.LIFT.anchor()[0],q)
 y=mix(n.EVERY.anchor()[1],n.LIFT.anchor()[1],rise)
 scale=mix(1.,118./238.,q)
 word=put(n.EVERY,x,y,scale)
 xx=mix(X,n.PRINT.anchor()[0],q)
 yy=mix(n.CAN.baseline,n.PRINT.baseline,q)
 line=put(n.CAN,xx,yy,mix(1.,118./145.,q),(n.CAN.anchor()[0],n.CAN.baseline))
 return delta(word,line),word,line
def claim(f):
 x,y,s=o.claimpose(f)
 a=put(o.W_FROM,x,y,s,(o.EC0,Y))
 u=tween(f,175.,1350.,184.,410.,201.,-360.,213.,-1310.,e=norm)
 return (u-((a[2]-X)-(a[1]-Y))/sqrt(2.)),a
def mark_gap(f,fn):
 marks=[fn(f,j) for j in range(3)]
 bb=[pad(x,y,size*.43) for x,y,size,*other in marks]
 return min(delta(bb[a],bb[b]) for a,b in ((0,1),(0,2),(1,2))),*bb
def news(f):return mark_gap(f,n.mark)
def unlock(f):return mark_gap(f,h.apartment)
def capsule(f):
 anchors=[m.symbol_position(f,j) for j in range(3)]
 bb=[pad(x,y,size*.43) for x,y,size,*other in anchors]
 labels=[label(o.CLIENTS[j],52.,346.,551.+j*150.,weight=482).ink for j in range(3)]
 keep=min(delta(bb[a],bb[b]) for a,b in ((0,1),(0,2),(1,2)))
 for j in range(3):
  if f>=889+j*9:keep=min(keep,delta(bb[j],labels[j]))
 return keep,*bb
def support(f):
 marks=[n.mark(f,j) for j in range(3)]
 bb=[pad(x,y,size*.43) for x,y,size,*other in marks]
 p=ease(f,2187.,2215.)
 v=ease(f,2210.,2237.)
 x=mix(X,n.OLD.anchor()[0],p)
 y=mix(n.SO.baseline,n.CAN.baseline,v)
 z=mix(151.,145.,p)/151.
 text=put(n.SO,x,y,z,(n.SO.anchor()[0],n.SO.baseline))
 return min(delta(elem,text) for elem in bb),*bb,text
def before(f):
 p=ease(f,2038.,2079.)
 z,y=h.distance(f)
 head=put(i.TRIO_LINE,X,408.-148.*p,mix(1.,.876,p))
 opening=put(i.REOPEN,X,y,z,(X,h.SEAM_Y))
 return min(delta(head,opening),head[1],opening[0],W-opening[2]),head,opening
def lift(f):
 nodes,zoom,travel,u,close,scale=b.fork_geometry(f)
 a=nodes[0];b0=nodes[1];c=nodes[2]
 radius=max(zoom*7.,scale*.139*u*(1.-close))
 centers=[pad(x,y,radius) for x,y in nodes]
 return min(delta(centers[j],centers[k]) for j,k in ((0,1),(1,2),(0,2))),*centers
def nearest(fn,first,last):
 values=[(fn(k)[0],k,fn(k)[1:]) for k in range(first,last+1)]
 smallest=min(values)
 print(f'{fn.__name__} {first}-{last} tightest {smallest[0]:.1f} @ {smallest[1]}',flush=True)
 if smallest[0]<10.:
  print('bounds',[','.join(str(round(x,1)) for x in box) for box in smallest[2]])
 return {'name':fn.__name__,'first':first,'last':last,'minimum':round(smallest[0],2),'frame':smallest[1]}
def activity(f):
 pts={}
 def point(name,xy):
  x,y=xy
  if -29.<x<1949. and -29.<y<1109.:pts[name]=(x,y)
 def box(name,ab):
  point(name+' TL',ab[:2]);point(name+' BR',ab[2:])
 if 9<=f<=41:
  _,first,last=opening(f);box('Three',first);box('customers',last)
 if 23<=f<=95:
  for j in range(3):
   top=Y+93.+(j-1)*118.+168.*(1.-ease(f,22.,43.))
   lock=ease(f,79.+.18*j,92.+.18*j)
   y=mix(top,o.SAME_Y,lock)
   x=o.SAME_X+75.*(1.-ease(f,80.,95.))
   point('blank '+str(j),(x,y))
 if 171<=f<=240:
  x,y,z=o.claimpose(f)
  box('once',put(o.W_TO,x,y,z,(o.EC1,Y)))
  shift=tween(f,175.,1350.,184.,410.,201.,-360.,213.,-1310.,e=norm)
  point('once face',m.loc(shift,0))
 if 266<=f<=346:
  a=ease(f,266.,299.);q=ease(f,305.,340.)
  l0=mix(o.ONCE.ink[0],218.,a)-284.*q
  top=644.-213.*a-492.*q
  point('Triage upper corner',(l0,top))
  phase=ease(f,307.,346.)
  xt=mix(mix(o.ONCE.ink[0],218.,a)+130.,t.TRI.ink[0],phase)
  yt=mix(644.-213.*a+98.,t.TRI.anchor()[1],phase)
  point('Triage header',(xt,yt))
 if 444<=f<=610:
  q=ease(f,444.,473.)*(1.-ease(f,584.,609.))
  point('Duplicate',(t.EDGE_X,773.-427.*q))
 if 501<=f<=523:box('You choose',choice(f)[1])
 if 653<=f<=675:
  p=ease(f,653.,675.)
  x=mix(990.,X,p);y=mix(m.HAND_Y,Y,p)
  w=mix(866.,2310.,p);k=mix(84.,1404.,p)
  box('Issue reveal',(x-w*.5,y-k*.5,x+w*.5,y+k*.5))
 if 743<=f<=770:
  p=ease(f,743.,769.)
  box('One issue',put(m.ONE,mix(X,m.FIRST_X,p),mix(Y,m.FIRST_Y,p),mix(1.,152./278.,p)))
 if 831<=f<=907:
  for j in range(3):point('requests '+str(j),m.symbol_position(f,j)[:2])
 if 948<=f<=979:
  for j in range(3):
   start=949.+j*3.2;p=ease(f,start,start+23.)
   point('requests row '+str(j),(mix(218.,-27.,p),mix(551.+150.*j,(80.,472.,766.)[j],p)))
 if 1056<=f<=1108:
  z=ease(f,1056.,1100.)
  plot=v.Plot(z)
  for j in range(3):point('chart endpoint '+str(j),plot.chart_point(j))
  x,y,k=v.title_pose(f)
  box('Plan the fix',put(v.HEAD,x,y,k,(X,Y)))
 if 1194<=f<=1278:
  nodes=b.fork_geometry(f)[0]
  for j in range(3):point('chart terminal '+str(j),nodes[j])
  point('GitHub edge',m.loc(mix(-1280.,1240.,ease(f,1206.,1240.)),0.))
 if 1326<=f<=1354:
  p=ease(f,1326.,1354.)
  box('Link',put(b.LINK,X,419.-178.*p,mix(1.,159./232.,p),(X,419.)))
  box('GitHub',put(b.TARGET,X,648.-256.*p,mix(1.,125./152.,p),(X,648.)))
 if 1400<=f<=1439:
  point('Issue key',lerps(l.TOKEN.anchor(),l.INDEX.anchor(),ease(f,1401.,1432.)))
  point('Title',lerps(l.SHORT.anchor(),l.TARGET_LINK.anchor(),ease(f,1402.,1438.)))
 if 1462<=f<=1486:point('Lin',lerps(u.STEM0.anchor(),u.STEM1.anchor(),ease(f,1462.,1486.)))
 if 1609<=f<=1635:
  point('m',lerps(u.M0.anchor(),u.M1.anchor(),ease(f,1613.,1635.)))
  point('the',lerps(u.THE0.anchor(),u.THE1.anchor(),ease(f,1609.,1630.)))
 if 1643<=f<=1752:
  _,left,mid,right=merge(f)
  for key,bb in [('when you',left),('merge',mid),('the code',right)]:box(key,bb)
 if 1801<=f<=1844:
  _,code,disc,done=slide(f)
  box('ENG-421',code);box('check',disc);box('Done',done)
 if 1869<=f<=1901:box('toggle',active(f)[1])
 if 1945<=f<=2002:
  p=ease(f,1945.,1987.);height=i.TRACK_H+1390.*ease(f,1963.,2002.)
  center=i.TRACK_Y-180.*ease(f,1956.,2002.)
  left=mix(i.TRACK_X-71.,-189.,p)
  box('switch opening',(left,center-height*.5,mix(i.TRACK_X+71.,2010.,p),center+height*.5))
 if 2038<=f<=2079:
  _,head,line=before(f);box('all three chats',head);box('reopen',line)
 if 2086<=f<=2130:
  for side in (-1,1):
   _,y,_=h.fold_state(f,side)
   point('reopen edge '+str(side),(X,y))
 if 2105<=f<=2165:
  for j in range(3):point('chat mark '+str(j),h.apartment(f,j)[:2])
 if 2187<=f<=2434:
  for j in range(3):point('answer mark '+str(j),n.mark(f,j)[:2])
 if 2258<=f<=2299:
  _,word,line=sending(f);box('everyone',word);box('So support',line)
 if 2356<=f<=2390:
  for j in range(3):
   center=m.along(*n.mark(f,j)[:2],X,n.REPLY_Y)
   width=42.+1330.*ease(f,2356.+j*2.,2386.+j*2.)
   point('reply '+str(j),m.loc(center+width*(j-1),0.,X,n.REPLY_Y))
 if 2515<=f<=2554:
  point('signature seam',m.loc(mix(1.,1310.,ease(f,2515.,2554.)),0.))
 return pts
def velocities():
 rows=[];prev={}
 for f in range(2700):
  a=activity(f)
  choices=[(math.dist(p,prev[x]),x) for x,p in a.items() if x in prev]
  rows.append(max(choices) if choices else (0.,''))
  prev=a
 groups={}
 for k,(v,n) in enumerate(rows):
  m0=groups.get(n,(0.,0))
  if v>m0[0]:groups[n]=(v,k)
 for n,(v,k) in sorted(groups.items(),key=lambda z:z[1][1]):
  if v>15.:print(f'{n:<24} {v:6.1f} @ {k}')
 return {k:[round(s,2),j] for k,(s,j) in groups.items()}
def main():
 guard.budget(proj,10)
 targets=[(opening,15,34),(choice,520,529),(capsule,842,913),(lift,1199,1278),(merge,1643,1752),(slide,1801,1844),(active,1892,1901),
          (before,2038,2086),(unlock,2087,2165),(news,2197,2432),(support,2187,2232),(sending,2257,2299)]
 hits=[nearest(*t) for t in targets]
 anchors=velocities()
 entry=min(f for f in range(175,213) if claim(f)[0]<0)
 print('same contact by bounding box',entry)
 print('first turn angle at 688',round(180.*ease(688.,675.,709.),2))
 print('two ledges',v.HEAD.ink,v.TAIL.ink)
 (proof/'motion-measures.json').write_text(json.dumps({'nearest':hits,'velocity':anchors},indent=2),encoding='utf-8')
if __name__=='__main__':main()

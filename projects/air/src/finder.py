from glass import *
# Folder Gallery measured against S-form macOS 26 user guide. One logical point is scaled at the lens.
X,Y,W,H=130.,146.,1210.,664.
SIDE,INFO=182.,301.
GX,GY=X+SIDE,Y+71.
GW,GH=W-SIDE-INFO,H-177.
CENTRE=GX+GW*.5
THUMBS=tuple((CENTRE+(i-1.5)*116,Y+H-51.) for i in range(4))
NAMES=['Amber','Pearl','Detail','Azure']
DURS=[5,4,3,7]
QUICK=(X+W-236,Y+H-55.)
def tiny(c,name,x,y,r=12,color='303337',alpha=1.,stroke=1.84):
 c.save();c.translate(x,y);c.scale(r/12,r/12)
 p=paint(color,alpha,stroke)
 def cur(d):c.drawPath(path(d),p)
 def lin(x,y,u,v):c.drawLine(x,y,u,v,p)
 def circ(x,y,r,solid=False):c.drawCircle(x,y,r,paint(color,alpha) if solid else p)
 def rr(x,y,w,h,r=1.68):rounded(c,x,y,w,h,r,color,alpha,stroke)
 if name=='Recents':
  circ(0,0,9.3);cur('M-3.54 1.5 L0 1.5 L0 -6')
 if name=='Shared':
  cur('M-10.23 -3.4 L2.1 -3.4 M9.6 1.47 L9.6 7.24 Q9.6 8.44 7.36 8.44 L-8.74 8.44 Q-10.23 8.44 -10.23 5.84 L-10.23 -6.68 Q-10.23 -8.42 -8.5 -8.42 L-5.01 -8.42 L-2.36 -6 L2 -6')
  circ(7.7,-5.95,4.24);circ(7.7,-7.24,1.3,1);lin(6.27,-4.24,9.02,-4.24)
 if name=='Desktop':
  rr(-10.68,-7.95,21.36,15.9,2.1);lin(-9.92,-4.58,9.92,-4.58);lin(-6,4.57,6,4.57)
 if name=='Documents':
  cur('M-7 8.29 L-7 -8.18 Q-7 -10 -5 -10 L.8 -10 L7 -3.7 L7 8 Q7 10 5 10 L-5 10 Q-7 10 -7 8.29 Z M.8 -10 L.8 -4.7 Q.8 -3.7 2 -3.7 L7 -3.7')
 if name=='Downloads':
  circ(0,0,9.42);cur('M0 -4.68 L0 5.5 M-4 1.65 L0 5.5 L4 1.65')
 if name=='AirDrop':
  circ(0,0,1.3,1)
  for a in [4.23,7.23,10.22]:
   c.drawArc(rect(-a,-a,a*2,a*2),121.,298.,False,p)
 if name=='Movies':
  rr(-10.,-7.9,20.,15.8);lin(-9.7,-1.7,9.7,-1.7)
  for u in [-6,-1,4]:lin(u,-7.4,u+3,-2.14)
 if name=='iCloud Drive':
  cur('M-6.12 5.73 C-12.47 5.6 -12.56 -2.58 -7.42 -3.44 C-6.54 -11.2 4.1 -11.53 5.28 -4.83 C11.86 -5.68 13.57 6.9 5.63 5.73 Z')
 if name=='Trash':
  cur('M-6.99 -4.62 L-5.91 9.18 L5.91 9.18 L6.99 -4.62 M-8.79 -6.82 L8.79 -6.82 M-2.9 -6.84 L-2.9 -9.68 L2.73 -9.68 L2.73 -6.84 M-2.1 -3 L-1.6 6.14 M2.1 -3 L1.6 6.14')
 if name in ['back','forward','down']:
  c.rotate(180 if name=='forward' else -90 if name=='down' else 0)
  cur('M4.12 -8.2 L-4.12 0. L4.12 8.2')
 if name=='gallery':
  rr(-10,-8.71,20.,11.91,2.41)
  for x0 in [-8.27,-2.76,2.76,8.27]:rr(x0-1.17,6.11,2.34,2.92,.17)
 if name=='columns':
  rr(-10.6,-8.68,21.2,17.36,2.45);lin(-3.53,-8.46,-3.53,8.46);lin(3.53,-8.46,3.53,8.46)
 if name=='icons':
  for a in [-1,1]:
   for b in [-1,1]:rr(a*5.2-3.74,b*5.2-3.74,7.48,7.48,1.19)
 if name=='list':
  for a in [-6.,0.,6.]:circ(-8.8,a,1.,1);lin(-3.74,a,8.75,a)
 if name=='group':
  for yy in [-6.,5.]:
   lin(-9.84,yy-3.8,9.64,yy-3.8)
   for xx in [-7.64,0.,7.64]:rr(xx-2.6,yy-.82,5.2,4.78,.85)
 if name=='tag':
  cur('M-9.83 -.7 L-.79 -9.81 L8.06 -9.81 Q10 -9.81 10 -7.97 L10 .56 L.53 10.02 Q-.24 10.77 -1.02 10.02 L-9.83 1.21 Q-10.58 .4 -9.83 -.7 Z')
  circ(5.34,-5.34,1.51,1)
 if name=='more':
  for a in [-6.9,0,6.9]:circ(a,0,1.9,1)
 if name=='info':
  circ(0,0,9.2);lin(-1.6,-1.53,.2,-1.53);lin(.2,-1.53,.2,5.07);lin(-1.63,5.07,2.22,5.07);circ(-.1,-5.03,1.19,1)
 c.restore()
def toolpill(c,x,y,w):
 shadow(c,x,y,w,42.,21.,7,21,.104)
 rounded(c,x,y,w,42.,21.,'FBFBFC',.951)
 rounded(c,x,y,w,42.,21.,'FFFFFF',.78,.84)
def sidebar(c):
 for j,color in enumerate(['FF5F57','FFBD2E','28C840']):
  x=X+32+j*28.5;y=Y+32.5
  c.drawCircle(x,y,8.79,paint(color))
  c.drawCircle(x,y,8.79,paint('000000',.091,.85))
 items=[('Recents',85),('Shared',124),('Favorites',175),('Applications',207),('Desktop',246),('Documents',285),('Downloads',324),('Movies',363),('Locations',415),('iCloud Drive',447),('AirDrop',486),('Trash',525),('Tags',576),('Project',610)]
 for name,position in items:
  x=X+46.;y=Y+position
  if name in ['Favorites','Locations','Tags']:
   text(c,name,X+29.,y+4.4,13.4,'40474F',1,opacity=.71)
   continue
  if name=='Applications':icon(c,'apps',x,y,11.06,'17191F')
  elif name=='Project':c.drawCircle(x,y,7.39,paint('FF8E13'))
  else:tiny(c,name,x,y,12.25,'15181B',1.,1.61)
  text(c,name,x+22.,y+5.25,15.96,'1C2025')
def toolbar(c):
 y=Y+32.2
 x=GX+11.
 toolpill(c,x,y-21,90.)
 tiny(c,'back',x+23.,y,11.3,'2D3034',.36,2.)
 tiny(c,'forward',x+67.,y,11.3,'2D3034',.8,2.)
 rule(c,x+45,y-12,x+45,y+12,.8,'343B44',.1)
 text(c,'Morpho',GX+116.,y+6.6,19.17,'363B42',1)
 x=X+W-INFO-202.
 toolpill(c,x,y-21,186.)
 for i,name in enumerate(['icons','list','columns','gallery']):
  z=x+24.+i*46.
  if name=='gallery':rounded(c,z-19.,y-17.,38.,34.,17.,'E5E5E6')
  if i and i<3:rule(c,z-23.,y-11,z-23.,y+11,.88,'34393E',.12)
  tiny(c,name,z,y,11.71,'414448',1.,1.7)
 x=X+W-INFO+5.
 toolpill(c,x,y-21.,59.)
 tiny(c,'group',x+20.4,y,11.7,'4B4F53',1,1.45)
 tiny(c,'down',x+43.,y,6.8,'4B4F53',1,3.)
 x+=79
 toolpill(c,x,y-21.,136.)
 icon(c,'share',x+24.,y,11.7,'4B4F53',1,1.86)
 tiny(c,'tag',x+68.,y,12.,'4B4F53',1,1.87)
 tiny(c,'more',x+113.,y,11.98,'4B4F53')
 toolpill(c,X+W-55.,y-21.,43.)
 search(c,X+W-32.6,y,9.98,'4B4F53',1.,2.21)
def info(c,idx,iconArt,trim=False):
 x=X+W-INFO+17.;y=Y+98.
 rounded(c,x,y,56.,40.,6.,'FFFFFF')
 c.save();c.clipRRect(rr(x,y,56.,40.,5.5),doAntiAlias=True);overlay(c,iconArt,x,y+4.25,56.);c.restore()
 rounded(c,x,y,56.,40.,5.5,'171D24',.118,.83)
 name=NAMES[idx]+'.mov'
 text(c,name,x+68.,y+14.76,18.16,'45494E',1)
 text(c,'QuickTime movie',x+68.,y+39.,15.21,'687079',0)
 text(c,'Information',x,y+95.,15.85,'464B4F',1)
 text(c,'Show More',X+W-16.,y+95.,13.4,'0671EF',0,1.)
 meta=[('Created','Today, 9:18 AM'),('Modified','Today, 9:41 AM' if trim else 'Today, 9:24 AM'),('Dimensions','1920 × 1080'),('Duration','00:0'+str(5 if trim else DURS[idx])),('Codecs','Apple ProRes 4444')]
 for j,(k,v) in enumerate(meta):
  yy=y+123.+j*30.7
  text(c,k,x,yy,13.7,'6C737A',0)
  text(c,v,X+W-16.,yy,13.7,'46494C',0,1.)
  if j<len(meta)-1:rule(c,x,yy+9.,X+W-16.,yy+9.,.79,'1C252D',.11)
 text(c,'Tags',x,yy+46.,16.,'565B60',1)
 rounded(c,x,yy+59.,INFO-33.,48.,8.,'FFFFFF',.817)
 text(c,'Add Tags…',x+6.,yy+77.,14.,'B3B7BF')
 for i,title in enumerate(['Trim','Quick Look','More']):
  x1=x+46.+i*88.;y1=Y+H-58.
  if title=='More':
   tiny(c,'more',x1,y1,8.26,'585D62')
   c.drawCircle(x1,y1,9.12,paint('585D62',1.,1.52))
  if title=='Trim':icon(c,'trim',x1,y1,11.91,'585D62')
  if title=='Quick Look':
   c.save();c.translate(x1,y1)
   c.drawPath(path('M-11 0 C-5 -9 5 -9 11 0 C5 9 -5 9 -11 0 Z'),paint('585D62',1.,1.51))
   c.drawCircle(0.,0.,3.72,paint('585D62',1.,1.52));c.restore()
  text(c,title,x1,y1+34.,12.86,'62676D',0,.5)
def finder(c,items,idx=0,paper=None,click=0,trim=False,fade=1):
 x=X;y=Y
 shadow(c,x,y,W,H,30.,22.,42.,.25)
 shadow(c,x,y,W,H,30.,4.,11.,.16)
 rounded(c,x,y,W,H,30.,'FFFFFF')
 c.save()
 c.clipRRect(rr(x,y,W,H,30.),doAntiAlias=True)
 rounded(c,x+W-INFO,y,INFO,H,0,'F9F9FA')
 rule(c,x+W-INFO,y,x+W-INFO,y+H,.87,'DADEE2')
 shadow(c,x+10.,y+9.,SIDE-10.,H-18.,22.,9.,24.,.082)
 if paper:
  c.save();c.clipRRect(rr(x+10.,y+9.,SIDE-10.,H-18.,22.),doAntiAlias=True);paper(c);c.restore()
 rounded(c,x+10.,y+9.,SIDE-10.,H-18.,22.,'F7FBFF',.859)
 rounded(c,x+10.,y+9.,SIDE-10.,H-18.,22.,'FFFFFF',.83,1.01)
 sidebar(c);toolbar(c)
 info(c,idx,items[idx],trim)
 # Large Gallery item
 pw=GW-58.;ph=pw*9./16.
 qx=CENTRE-pw/2.;qy=GY+(GH-ph)/2.
 c.save();c.clipRRect(rr(qx,qy,pw,ph,8.2),doAntiAlias=True);overlay(c,items[idx],qx,qy,pw,ph);c.restore()
 rounded(c,qx,qy,pw,ph,8.2,'202938',.09,.86)
 c.drawCircle(CENTRE,qy+ph/2,24.5,paint('F7F9FA',.875));c.drawCircle(CENTRE,qy+ph/2,24.5,paint('516273',.26,.91))
 icon(c,'play',CENTRE,qy+ph/2,10.74,'3B4046',.81)
 for i,(xx,yy) in enumerate(THUMBS):
  k=1.-.057*click if i==idx else 1.
  c.save();c.translate(xx,yy);c.scale(k,k)
  if i==idx:rounded(c,-54.,-34.25,108.,68.5,8.,'C7C8CB')
  c.save();c.clipRRect(rr(-48.,-27.,96.,54.,3.28),doAntiAlias=True)
  overlay(c,items[i],-48.,-27.,96.,54.);c.restore()
  rounded(c,-48.,-27.,96.,54.,3.28,'111B27',.07,.75)
  c.restore()
 c.restore()
 rounded(c,x,y,W,H,30.,'131719',.187,1.08)
 rounded(c,x+1.,y+1.,W-2.,H-2.,29.,'FFFFFF',.88,1.17)

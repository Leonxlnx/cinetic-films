from glass import *
QLX=285.;QLY=202.
W=900.;H=506.25
TRIM_X=QLX+668.;TRIM_Y=QLY+20.
LEFT=QLX+81.
TOP=QLY+H-29.
HBAR=45.;TRACK=801.
DONE_X=QLX+865.;DONE_Y=TRIM_Y
def alignment(c,t,left,top,part):
 if not part:return
 # Time HUD stays inside the preview.
 tx=min(max(left,QLX+55),QLX+857)
 sub=int(round(t*7*60))
 stamp=f'0:{sub//60:02d}.{round(sub%60/60*100):02d}'
 dark='242930'
 shadow(c,tx-34.5,top-39.,69.,26.,9.,3.,5.,.14*part)
 rounded(c,tx-34.5,top-39.,69.,26.,9.,dark,.863*part)
 c.drawPath(path(f'M{tx-5.8} {top-13.2} L{tx+.2} {top-7.5} L{tx+5.8} {top-13.2} Z'),paint(dark,.863*part))
 text(c,stamp,tx,top-21.38,13.7,'FFFFFF',1,.5,kern=0.,opacity=part)
def carrier(c,paper):
 x,y=QLX,QLY
 w,h=W+12.,H+47.
 shadow(c,x,y,w,h,21,17,35,.319)
 shadow(c,x,y,w,h,21,4,8,.183)
 glass(c,x,y,w,h,21,paper,.876,.068,'E1E3E4')
def preview(c,film,strip=None,name='Azure.mov',progress=.41,inpoint=.12,outpoint=.866,paper=None,play=False,
            press=0.,handling=0.,active=0,done=0.,hover=0.,unfold=1.,prepared=False):
 x,y=QLX,QLY
 w,h=W+12.,H+47.
 if not prepared:carrier(c,paper)
 icon(c,'close',x+19.,y+20.,8.,'52575A')
 icon(c,'full',x+39.,y+20.,8.,'52575A')
 text(c,name,x+58.,y+25.15,14.4,'343739',1)
 if strip is None:
  if hover or press:rounded(c,TRIM_X-15.5,TRIM_Y-13.,31.,26.,8.,'131415',.065*hover+.132*press)
  icon(c,'trim',TRIM_X,TRIM_Y,11.-.67*press,'3E454A')
  icon(c,'share',x+w-211.,y+20.,8.34,'4D5052')
  rounded(c,x+w-191.,y+8.,180.,24.6,13.,'131415',.066)
  text(c,'Open with QuickTime Player',x+w-101.,y+24.7,12.41,'232527',0,.5)
 else:
  changed=inpoint>0.001 or outpoint<.999
  for j,word in enumerate(['Revert','Done']):
   cx=DONE_X-75.+75.*j;cy=DONE_Y
   rounded(c,cx-32.,cy-12.5,64.,25.,13.,'0878F7' if j else '1C252D',.989 if j else .078)
   if j and done:rounded(c,cx-32.,cy-12.5,64.,25.,13.,'031B59',.28*done)
   text(c,word,cx,cy+4.8,13.2,'FFFFFF' if j else '25282A',1,.5,opacity=1 if j or changed else .48)
 w0=x+6;h0=y+41.
 c.save();c.clipRRect(rr(w0,h0,W,H,16.),doAntiAlias=True)
 overlay(c,film,w0,h0,W,H)
 c.restore()
 if strip is not None:
  px,py=LEFT,TOP
  left,top=px-57.,py-10.
  c.save();c.translate(x+456.,py+HBAR*.5)
  c.scale(.72+.28*unfold,.63+.37*unfold);c.translate(-x-456.,-py-HBAR*.5)
  shadow(c,left,top,870.,HBAR+20.,18.,7,15,.217)
  rounded(c,left,top,870.,HBAR+20.,18.,'202329',.826)
  rounded(c,left,top,870.,HBAR+20.,18.,'F7FBFF',.38,1.)
  icon(c,'play',left+29.,top+HBAR*.5+10.,9.5,'F9F9F9')
  c.save();c.clipRRect(rr(px,py,TRACK,HBAR,5.),doAntiAlias=True)
  for i,t in enumerate(strip):
   jump=TRACK/len(strip)
   overlay(c,t,px+i*jump,py+(HBAR-jump*9./16.)*.5,jump+.17)
   if i:rule(c,px+i*jump,py,px+i*jump,py+HBAR,.7,'192028',.16)
  c.restore()
  a=px+TRACK*inpoint;b=px+TRACK*outpoint
  rounded(c,px,py,a-px,HBAR,2.5,'020408',.66)
  rounded(c,b,py,px+TRACK-b,HBAR,2.5,'020408',.66)
  if a+11.<=px+TRACK*progress<=b-11.:
   rule(c,px+TRACK*progress,py-1.,px+TRACK*progress,py+HBAR+1.,2.2,'0D1014',.51)
   rule(c,px+TRACK*progress,py-1.,px+TRACK*progress,py+HBAR+1.,1.4,'FFFFFF')
  rounded(c,a,py-1,b-a,HBAR+2.,4.,'FFCA0C',1,3.)
  for i,v in enumerate([a,b-10]):
   caught=handling if active==i else 0
   rounded(c,v,py-1.,10.,HBAR+2.,2.,'FFCA0C')
   rounded(c,v,py-1.,10.,HBAR+2.,2.,'FFFFFF',caught*.15)
   rule(c,v+3.46,py+14.4,v+3.46,py+30.45,1.14,'775600')
   rule(c,v+6.62,py+14.4,v+6.62,py+30.45,1.14,'775600')
   if caught:alignment(c,[inpoint,outpoint][i],v+5.,py,caught)
  c.restore()
 elif play:
  left,top=x+236.,h0+H-77.
  shadow(c,left,top,436.,58.,26.,7,13,.183)
  rounded(c,left,top,436.,58.,26.,'1B2229',.745)
  rounded(c,left,top,436.,58.,26.,'FFFFFF',.35,1.)
  icon(c,'pause',left+30.,top+29.,9.,'FFFFFF')
  text(c,'0:0'+str(int(progress*7.)),left+54.,top+34.,14.1,'FFFFFF')
  rounded(c,left+94.,top+27.,277.,4.,2.,'FFFFFF',.27)
  rounded(c,left+94.,top+27.,277.*progress,4.,2.,'FFFFFF')
  rounded(c,left+92.+277.*progress,top+22.,4.,14.,1.8,'FFFFFF')
  text(c,'0:07',left+383.,top+34.,14.1,'FFFFFF')

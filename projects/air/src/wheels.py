from cut_tools import *
IX=1108.;IW=362.
GLOBAL=(IX+IW*.5-1.,235.)
SAT_RADIUS=58.34
def saturation_point(value,xy=GLOBAL):
 # Signed travel along the left arc.
 a=max(-.75,min(.75,(value-1.)*.757))
 return xy[0]-SAT_RADIUS*cos(a),xy[1]-SAT_RADIUS*sin(a)
@lru_cache(1)
def chroma():
 # The field drops to neutral toward the center. This is a painted UI element, separate from the shader doing the correction.
 side=720
 axis=(np.arange(side,dtype='f4')+.5)*2./side-1.
 x,y=np.meshgrid(axis,axis)
 a=np.arctan2(y,x)
 r=np.hypot(x,y)
 hsv=np.empty((side,side,3),'f4')
 hsv[:,:,0]=(-a*180/pi-103.2)%360
 t=np.clip((r-.624)/.393,0.,1.)
 hsv[:,:,1]=t**1.19
 hsv[:,:,2]=.091+.383*(t**1.93)
 rgb=cv.cvtColor(hsv,cv.COLOR_HSV2RGB)
 rgb+=.041*np.exp(-((r-.854)/.175)**2)[:,:,None]*rgb
 left=np.maximum(0.,np.abs(x)-.35)
 bottom=np.maximum(0.,np.abs(y)-.35)
 ribbon=.078*(np.exp(-(y/.008)**2)*np.minimum(1.,left*2.52)+np.exp(-(x/.008)**2)*np.minimum(1.,bottom*2.52))
 rgb+=ribbon[:,:,None]
 alpha=np.clip((.998-r)*240.,0.,1.)
 out=np.empty((side,side,4),'u1')
 out[:,:,:3]=(np.clip(rgb,0.,1.)*255.*alpha[:,:,None]).astype('u1')
 out[:,:,3]=(255.*alpha).astype('u1')
 return skimage(out,False)
def dial(c,x,y,value=1.,radius=52.,selected=False,pressed=0.):
 c.save()
 c.translate(x,y)
 c.scale(radius/52.,radius/52.)
 for side in (-1,1):
  p=paint('FFFFFF',1,11.27)
  p.setStrokeCap(sk.Paint.kButt_Cap)
  colors=['5246EC','49447C','424247'] if side<0 else ['AEAEAE','696969','303030']
  p.setShader(sk.GradientShader.MakeLinear([(0,-42.2),(0,42.2)],[hexcol(x) for x in colors],None))
  c.drawArc(rect(-57.86,-57.86,115.72,115.72),135 if side<0 else -45,90,False,p)
 overlay(c,chroma(),-52.32,-52.32,104.64,104.64)
 c.drawCircle(.0,.0,52.05,paint('B2B2B2',.89,.81))
 for bright in [False,True]:
  c.save()
  c.rotate(180. if bright else degrees((value-1.)*.757))
  c.drawPath(path('M-63.7 0 L-51.92 -4.74 L-51.92 4.74 Z'),paint('FEFEFE' if not bright and (selected or pressed) else 'BDBDBD'))
  c.restore()
 c.drawCircle(0.,0.,7.14,paint('292929'))
 c.drawCircle(0.,0.,5.42,paint('9D9D9D',1.,.86))
 c.drawCircle(0.,0.,4.51,paint('A9A9AA' if selected else '343434'))
 tool(c,'refresh',38.9,52.36,12.11,'A1A1A1',.84,2.1)
 c.restore()
def paint_wheels(c,gain=1.,hit=0.,hot=False,press=0.,label='Amber'):
 x=IX;w=IW
 rounded(c,x,75.,w,478.,0.,'212121')
 rule(c,x,75.,x,553.,1.4,'080808')
 for i,name in enumerate(['film','color','sound','circle']):
  tool(c,name,x+19.+21.6*i,90.88,15.2 if name!='color' else 17.68,'BBBBBD',1.,1.25)
 text(c,label,x+181.,95.52,11.94,'939399',0,.5)
 text(c,timecode(250),x+w-16.,95.52,11.8,'949494',0,1.)
 rounded(c,x+6.46,109.46,w-13.12,21.21,2.64,'2D2D2D')
 if press:rounded(c,x+6.46,109.46,w-13.12,21.21,2.64,'FFFFFF',.097*press)
 rounded(c,x+6.46,109.46,w-13.12,21.21,2.64,YELLOW,.88,.87)
 check(c,x+18.76,120.,10.82,ACCENT,True)
 text(c,'Color Wheels 1',x+35.,124.01,11.93,'C1C1C2')
 tool(c,'below',x+122.4,120.,12.8,'A6A7A8',1.,2.55)
 rounded(c,x+w-90.,115.,11.5,9.92,.1,'808081',1,.67);c.drawOval(rect(x+w-89.,116.1,9.5,7.72),paint('828286',1.,.74))
 c.save();c.translate(x+w-31.,120.);c.rotate(45.)
 rounded(c,-3.1,-3.1,6.2,6.2,.3,'141414',1.,1.22);c.restore()
 tool(c,'below',x+w-14.,120.,12.8,'A4A5A6',1.,2.56)
 text(c,'View',x+w-29.,150.5,11.9,'C0C0C2',0,1.)
 tool(c,'below',x+w-18.,146.,12.7,'ADADB0',1.,2.52)
 rounded(c,x+7.61,160.,w-15.67,392.,3.7,'161616')
 rounded(c,x+7.61,160.,w-15.67,392.,3.7,'2A2A2A',1.,1.9)
 for name,xx,yy in [('GLOBAL',GLOBAL[0],GLOBAL[1]),('SHADOWS',x+84.,353.),('HIGHLIGHTS',x+w-84.,353.),('MIDTONES',GLOBAL[0],471.)]:
  act=name=='GLOBAL'
  text(c,name,xx,yy-59.23,9.2,'A4A4A5',1,.5,kern=.035)
  dial(c,xx,yy,gain if act else 1.,52.,act and (hot or gain!=1.),hit if act else 0.)
def test():
 s,c=View(1287.,279.,387.).start(960,540,'161616')
 paint_wheels(c,1.52,1,True)
 x,y=saturation_point(1.52)
 pointer(c,x-4.,y-2.,22.,1.)
 save(pixels(s),proof/'saturation.png')
if __name__=='__main__':test()

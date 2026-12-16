"""The active Iris.01 animation channel, over the same motion being edited.

All time coordinates here are scene frames, distinct from the 2,700 frame
launch edit. Blender's native Euler Y keys hold at the two blade stops.
"""
from direction import *

TOP=523.
Z=2.19
W=1920./Z
H=(1080.-TOP)/Z
LEFT=211.
BOTTOM=H-24.
AXIS=86.
SPAN=46.
STEP=(W-LEFT-45.)/SPAN
def at(f):return LEFT+26.+(f-40.)*STEP
def value(v):return AXIS+v*3.786
def key_xy(end):return np.array((Z*at(end),TOP+Z*value(0.)))
def time_xy(frame):return np.array((Z*at(frame),TOP+Z*35.4))

def channels(c):
    E.box(c,0,24,LEFT,H-24,'292929')
    E.search(c,4,27,LEFT-8)
    for i,(tag,ico,fill,ink) in enumerate([
            ('Iris.01','mesh_data','12385F','F4F4F4'),
            ('Iris.01Action','graph','143D5C','E1E9F7'),
            ('Object Transforms','object_data','143D18','C0CCC1')]):
        x=i*6.
        y=49.+19.1*i
        E.box(c,x,y,LEFT-x,18.3,fill)
        E.down(c,x+8,y+9.2,3.55)
        E.icon(c,ico,x+22.,y+9.1,14.4,'D3D7DA')
        E.icon(c,'hide_off',x+37.,y+9.1,13.2,'C8D2D9')
        E.label(c,x+48.,y+9.2,tag,11.6,ink)
        if i==2:
            E.icon(c,'checkbox_hlt',LEFT-25.,y+9.,12.8,'AFC7B1')
            E.icon(c,'unlocked',LEFT-10.,y+9.,12.7,'AAC3B0')
    E.box(c,17.,106.8,LEFT-17.,18.5,'414141')
    E.box(c,17.,106.8,17.,18.5,'86D600')
    E.icon(c,'hide_off',25.3,116.1,14.8,'FFFFFF')
    E.label(c,39.,116.1,'Y Euler Rotation',11.7,'FFFFFF')
    for i,item in enumerate(['modifier','checkbox_hlt','unlocked']):
        E.icon(c,item,LEFT-42.+i*16.,116.,13.95,'DEDEDE')
    E.line(c,LEFT,25.,LEFT,H-2.,'191919',1.45)

def bar(c):
    E.box(c,0,0,W,25,'272727')
    E.btn(c,7,3,'graph',31,True)
    E.row(c,50.,12.7,['View','Select','Marker','Channel','Key'],11.6,14.)
    E.inset(c,283.,3.,92.,19.,'585858')
    E.icon(c,'normalize_fcurves',294.,12.5,15.,'D2D2D2')
    E.label(c,306.,12.4,'Normalize',11.4)
    E.btn(c,375.,3.,'normalize_fcurves',20,False,True)
    x=W-313.
    E.toggle(c,x,3.,['select_set','select_extend','select_subtract'],0,19.)
    E.btn(c,x+62.,3.,'ipo_bezier',19.)
    E.btn(c,x+86.,3.,'filter',30.,True)
    E.btn(c,x+122.,3.,'snap_on',20.,False,True)
    E.name_btn(c,x+142.,3.,108.,'Nearest Frame')
    E.btn(c,x+257.,3.,'prop_off',19.)
    E.btn(c,x+276.,3.,'smoothcurve',31.,True)

def background(c):
    E.start(c,0.,TOP,Z)
    E.box(c,0,-1.,W,H+3.,'202020')
    E.box(c,LEFT,24.,W-LEFT,H-24.,'414141')
    E.box(c,LEFT,24.,W-LEFT,22.,'272727')
    for f in range(40,87):
        x=at(f)
        E.line(c,x,46.,x,BOTTOM+2.,'333333' if f%5 else '262626',.68)
        if f%5==0:E.label(c,x,35.9,str(f),11.35,'B3B3B3',.5)
    for val in range(-5,36,5):
        yy=value(val)
        E.line(c,LEFT,yy,W,yy,'323232' if val%10 else '282828',.63)
        if val%10==0:
            c.save()
            c.translate(LEFT+9.,yy)
            c.rotate(-90.)
            E.label(c,0.,0.,f'{-val}°',10.85,'C7C7C7',.5)
            c.restore()
    E.box(c,LEFT,BOTTOM+2.,W-LEFT,H-BOTTOM,'303030')
    E.box(c,LEFT+4.,H-8.,W-LEFT-16.,5.3,'626262',2.55)
    E.box(c,W-9.,48.,5.8,H-62.,'666666',2.65)
    channels(c)
    bar(c)
    E.line(c,0,0,W,0,'191919',1.66)
    E.finish(c)

def graphic(c,frame,end,hover=False,drag=False):
    """Render the native cubic handles, including the newly moved end stop."""
    E.plate(c,'iris curve fields',background)
    E.start(c,0.,TOP,Z)
    keys=[(47.,0.),(56.,31.5),(59.,31.5),(end,0.)]
    xys=[(at(k),value(v)) for k,v in keys]
    E.clip(c,LEFT+1.,46.,W-LEFT-12.,BOTTOM-45.)
    p=E.sk.Path().moveTo(LEFT+1.,AXIS)
    p.lineTo(*xys[0])
    for (x0,y0),(x1,y1) in zip(xys,xys[1:]):
        delta=(x1-x0)/3.
        p.cubicTo(x0+delta,y0,x1-delta,y1,x1,y1)
    p.lineTo(W,AXIS)
    c.drawPath(p,E.line_paint('87DC00',1.35))
    q=xys[-1]
    d=(end-59.)/3.*STEP
    for side in (-1.,1.):
        x=q[0]+side*d
        E.line(c,*q,x,q[1],'E1A553',.93)
        E.dot(c,x,q[1],1.93,'EDAF63','1D1D1D',.69)
    for i,pt in enumerate(xys):
        if i==3:
            if hover:E.dot(c,*pt,5.75,None,'BAFFFFFF',1.1)
            E.dot(c,*pt,3.78 if drag else 3.41,'FFAE45','0F0F0F',1.)
        else:E.dot(c,*pt,2.83,'0A0A0A')
    E.finish(c)
    E.playhead(c,at(frame),27.,H-29.,frame)
    E.finish(c)

def sample(frame,end):
    if frame<=59:return native('iris',frame)
    return native('iris',59.+13.*progress(frame,59.,end))


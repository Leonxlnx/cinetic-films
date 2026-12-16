"""Camera plan from hotspot selection through the prototype's first click."""
from controls import *
from workspace import rail,toolbar

PANEL_X=2172.
PANEL_Y=-330.
UI=4.45
MOD_X=3478.
MOD_Y=-110.
MOD_SCALE=4.34
END_PANEL=4728.

def pulse_click(g,cam,b,clicks,pos,u=1.,held=None):
    x,y=cam.at(*pos)
    cursor(g.fg,x,y,u*.99*cam.z,b,clicks,held)

def to_prototype(g,b):
    # The first inspector crop is a view of the selected image on artboard A.
    a=Cam(1476,477,1.207)
    hero=Cam(960,513,.826)
    p=glide(b,4.27,6.42)
    f=ramp(b,5.3,8.35)
    cam=a.mix(hero,p).mix(Cam(979,540,.78),f)
    cam=cam.mix(Cam(869,495,.407),ease(b,6.79,8.4))
    cam=cam.mix(Cam(2428,122,1.19),glide(b,9.21,10.96))
    cam=cam.mix(Cam(2449,129,1.235),ramp(b,10.86,12.58))
    proto=g.center>=11.16
    g.rack=.58*ramp(b,9.95,10.96)
    canvas(g,cam,b,False,True,proto)
    if b<10.22:
        xx,_=cam.at(-1505,0)
        if xx+UI*cam.z*290>0:rail(g.fg,xx,0,UI*cam.z)
        xx,yy=cam.at(968,1602)
        if yy<1180:toolbar(g.fg,xx,yy,UI*cam.z)
    x,y=cam.at(PANEL_X+632.*(1.-ramp(b,5.47,8.35)),PANEL_Y)
    if x<1920:
        u=UI*cam.z
        panel(g.fg,x,min(y,0.),u,b,proto)
    tab=(PANEL_X+UI*128.,PANEL_Y+67.*UI)
    pos=curve_path(b,[(3.8,1548,505),(4.34,1548,505),(5.9,1580,545,-10),(6.88,1663,555,-30),(8.58,2098,360,36),(9.05,2109,348),(11.03,*tab,89),(11.42,*tab),(12.48,tab[0]+28,tab[1]+15,-5)])
    pulse_click(g,cam,b,[4,11.16],pos,1.18)
    return cam

def wire(g,b):
    # Editorial match on the pointer tip at the newly revealed connection node.
    dx=ORB[0]+ORB[2];dy=ORB[1]
    ex,ey=OFFSET[0],OFFSET[1]+540.
    cam=Cam(1673.,493.,1.02).mix(Cam(1685.,482.,1.137),ramp(b,12.45,15.1))
    cam=cam.mix(Cam(2216.,666.,.863),ramp(b,15.02,18.55))
    cam=cam.mix(Cam(2186.,723.,.366),ease(b,18.53,20.56,2.1))
    cam=cam.mix(Cam(2184.,701.,.373),ramp(b,20.24,21.67))
    cam=cam.mix(Cam(3870.,401.,.872),glide(b,21.25,23.98))
    linked=b>=17.91
    if b>=22.42:g.rack=arrival(b,22.43,22.87)
    canvas(g,cam,b,True,True,True,linked)
    pos=curve_path(b,[(12.45,2061,316),(13.36,1710,485,-32),(13.75,1713,489),(14.81,dx,dy,-15),(15.04,dx,dy),(18.44,ex+118,ey-23,-63),(18.69,ex+118,ey-23),(19.8,ex+183,ey+63,19),(21.54,ex+173,ey+69),(23.98,MOD_X+321,MOD_Y+401,-125)])
    k=arrival(b,17.90,18.17)
    linkX=mix(pos[0],ex,k)
    linkY=mix(pos[1],ey,k)
    connection(g.fg,cam,b,linkX,linkY,linked)
    if b>=22.42:
        x,y=cam.at(END_PANEL,PANEL_Y)
        if x<1930:panel(g.c,x,min(0.,y),UI*cam.z,b,True,connected=True)
        interaction(g,cam,b)
    # The camera magnification changes. The pointer travels with the active surface.
    pulse_click(g,cam,b,[15.],pos,1.19,(15.,18.43))
    return cam

def interaction(g,cam,b):
    pop=arrival(b,22.43,22.87)
    if pop<.004:return
    g.rack=pop*(1.-ramp(b,34.66,35.94))
    f=g.fg
    x,y=cam.at(MOD_X,MOD_Y)
    if x+(252.*MOD_SCALE+135.)*cam.z<0:return
    layer(f,pop)
    xf(f,x,y+14*(1.-pop),MOD_SCALE*cam.z*(.985+.015*pop))
    modal(f,b,g.center)
    f.restore()
    f.restore()

def detail(g,b):
    v=MOD_SCALE
    def focus(x,y,z):return Cam(MOD_X+x*v,MOD_Y+y*v,z)
    cam=Cam(3870.,401.,.872)
    # Keep the header, the trigger and the destination together for one read.
    # The larger first crop holds a constant top edge into the next move.
    cam=cam.mix(focus(126,92,1.14),ramp(b,23.98,25.19))
    cam=cam.mix(focus(125,161,1.22),ramp(b,25.46,27.05))
    cam=cam.mix(focus(141,222,1.086),ease(b,27.,28.19))
    cam=cam.mix(focus(150,236.4,1.24),ramp(b,28.18,30.))
    cam=cam.mix(focus(126,197,1.44),out(b,30,31.48))
    cam=cam.mix(focus(130,216,1.39),ramp(b,31.63,34.34))
    cam=cam.mix(focus(137,160,.734),ease(b,34.71,35.96))
    play_x=END_PANEL+142*UI
    play_y=PANEL_Y+24*UI
    cam=cam.mix(Cam(play_x-98,play_y+192,1.83),glide(b,35.84,37.49))
    cam=cam.mix(Cam(play_x-97,play_y+187,1.87),ramp(b,37.49,38.38))
    g.rack=1.-ramp(b,34.66,35.94)
    canvas(g,cam,b,True,True,True,True)
    connection(g.fg,cam,b,OFFSET[0],OFFSET[1]+540.,True)
    # Keep the inspector in the shot until the pan has cleared its outer shadow.
    interaction(g,cam,b)
    x,y=cam.at(END_PANEL,PANEL_Y)
    if x<1930:
        u=UI*cam.z
        panel(g.c,x,min(0.,y),u,b,True,down=b>37.3,connected=True)
    # The tangent crosses the two highlighted row boundaries on their sound cues.
    pos=curve_path(b,[(23.98,74,92),(24.6,79,108,5),(25.47,82,152,1),
                     (26.87,222,173,-18),(27.17,222,176),(28.85,213,224),
                     (30.19,213,224),(31.29,191,197,-1),(32.54,176,238,-12),
                     (33.01,176,238),(34.5,183,247,3),(35.85,246,201,3)])
    px,py=MOD_X+pos[0]*v,MOD_Y+pos[1]*v
    pp=ramp(b,35.9,37.79)
    px=mix(px,play_x+1,pp)
    py=mix(py,play_y,pp)+sin(pi*pp)*127.
    pulse_click(g,cam,b,[27.,30.,32.64,38.],(px,py),1.18)
    return cam

def preview(g,b):
    p=out(b,42.,42.+.9/B)
    z=1.+.017*(1.-ramp(b,38.22,39.58))
    x=960*(1-z)
    y=540*(1-z)
    poster(g,p,x,y,z)
    px,py=curve_path(b,[(38.23,1143,190),(39.76,1289,679,-4),(40.1,1297,689),(41.8,1469,469,-19),(42.1,1469,469),(42.94,1474,516),(43.82,1848,1156,-145)])
    if b<43.68:cursor(g.fg,px,py,1.25,b,[42.],opacity=1-ramp(b,42.85,43.53))

def prototype(g,b):
    t=g.center
    if t<12.45:to_prototype(g,b)
    elif t<23.98:wire(g,b)
    elif t<38.23:detail(g,b)
    else:preview(g,b)

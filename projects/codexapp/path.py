"""A short arc across the open mark. Bank and camera distance are independent."""
from transport import *
START_TOUCH=1937.
def study_path(knots,f,damp=.86):
    if f<=knots[0][0]:return knots[0][1:]
    if f>=knots[-1][0]:return knots[-1][1:]
    for i,b in enumerate(knots):
        if b[0]<=f:continue
        a=knots[i-1]
        l=knots[max(i-2,0)]
        r=knots[min(i+1,len(knots)-1)]
        dur=b[0]-a[0]
        u=(f-a[0])/dur
        v=1.-u
        blend=u*u*(3.-2.*u)
        front=damp*dur*u*v*v/(b[0]-l[0]) if i>1 else .0
        back=-damp*dur*u*u*v/(r[0]-a[0]) if i+1<len(knots)else .0
        return tuple(mix(x,y,blend)+front*(y-p)+back*(q-x) for x,y,p,q in zip(a[1:],b[1:],l[1:],r[1:]))
def reach_path(f,origin):
    # Principal point, apparent size, three bank axes, lighting azimuth, focal depth, touch.
    knots=[
       (1985.,*origin),
       (1997.,951.,551.,269.,-9.,2.,-17.,.105,.269,.51),
       (2015.,984.,521.,419.,-19.,19.,-8.,.216,.336,.32),
       (2026.,964.,546.,565.,-34.,18.,8.,.306,.354,.24),
       (2035.,1096.,585.,1057.,-18.,42.,3.,.442,.367,.225),
       (2045.,1266.,377.,1613.,22.,56.,11.,.621,.332,.21),
       (2058.,1198.,343.,1860.,27.,60.,15.,.681,.339,.19),
       (2075.,1153.,311.,2033.,30.,62.,18.,.742,.343,.18),
       (2094.,1170.,279.,1947.,32.,63.,22.,.821,.337,.19),
       (2108.,1217.,354.,1627.,31.,60.,20.,.89,.32,.195),
       (2118.,1076.,517.,961.,21.,30.,13.,1.035,.312,.24),
       (2131.,956.,521.,428.,-1.,-21.,-7.,1.058,.282,.28),
       (2146.,962.,501.,414.,-25.,-26.,-14.,.708,.319,.34),
       (2160.,965.,532.,328.,-21.,-15.,-19.,.364,.277,.424),
       (2189.,*origin)]
    return study_path(knots,f)
def environment(scene):
    scene.clear((.0,.0,.0))
    ui=scene.ui
    target=TAP[15].strip()
    key=target.split(' ')[0]
    assert key=='mark.onclick'
    size=123.
    slide=24.*(2.*coast(scene.now*60.,2036.,2116.)-1.)
    ws=ui.press.width(key,size,'mono',.0)
    colors=[0xf1fbff if i<len(key) else 0x243965 for i in range(len(target))]
    ui.text(target,956.+slide-ws*.5,540.,size,'mono',0xffffff,1.,track=.0,parts=colors)
    for i,ln in [(-1,15),(1,17),(2,18)]:
        label=TAP[ln-1].strip()
        ui.text(label,960.+slide*.73,540.+192.*i,84.,'mono',0xb7e6ff,.244 if i==1 else .141,track=.0,ax=.5)
    scene.keep('fore')
    scene.clear()
def lamp(f,v):
    a=coast(f,2038.,2048.)*(1.-coast(f,2101.,2111.))
    drift=coast(f,2036.,2116.)
    light=(.0,.54,.91,1.14)[v]
    return a*light,.112*drift+.063,drift,float(v)
def focus_plane(scene,f,distance,v):
    force=coast(f,2022.,2053.)*(1.-coast(f,2100.,2128.))
    if force<.0001:return
    g=scene.gl
    if 'depthSave' not in scene.programs:
        scene.compile('depthSave',source('depth.glsl'))
        scene.compile('aperture',source('aperture.glsl'))
    scene.flush()
    g.disable(gl.BLEND | gl.DEPTH_TEST)
    scene.full('depthSave',scene.plates['fore'],(('frame',scene.units['image']),'trueDepth'),lens=distance)
    scene.units['fore'].build_mipmaps(0,6)
    scene.units['fore'].filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    z=study_path([(2022.,.57),(2039.,.83),(2046.,.90),(2074.,.932),(2109.,.93),(2128.,.63)],f)[0]
    strength=(.0,12.,21.,29.)[v]
    scene.full('aperture',scene.image,('fore',),focus=(z,strength*force,distance,31.))

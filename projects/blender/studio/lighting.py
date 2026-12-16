"""Material detail under a moving key and a clean, seamless paper sweep."""
from direction import *
import actions as A

@cut(1025,'Connect the Bump normal to the Principled shader')
def cable(f,t):
    bump_x,bump_y,bump_z=181.,313.,3.45
    node_x,node_y,node_z=1192.,71.,2.56
    source=vec(bump_x+157.*bump_z,bump_y+36.*bump_z)
    dest=vec(node_x,node_y+189.*node_z)
    grip=1036<=f<1066
    if t<1036:xy=curved(t,1023,1036,(567.,589.),(643.,462.),(660.,432.),source,follow)
    else:xy=curved(t,1038,1064,source,(908.,377.),(1105.,566.),dest,soft)
    def gui(c):
        def base(cc):
            E.shader_ground(cc,0.,0.,1920.,1080.,30.,17.,15.)
            E.wire(cc,(-350.,679.),(bump_x,bump_y+bump_z*146.),7.65,'A1A1A1')
            E.bump(cc,bump_x,bump_y,bump_z)
            E.shader_node(cc,node_x,node_y,node_z,'F65A18',.04,.43,dest=(2223.,498.))
        E.plate(c,'normal source editor',base)
        if grip:
            hot=f>=1059
            E.wire(c,source,dest if hot else xy,7.36,'9393D8',dot_end=not hot)
            E.socket(c,*source,'8B8DD2',14.3)
            if hot:
                E.dot(c,*dest,16.9,'AFB4E6','B0D1FF',1.8)
                E.socket(c,*dest,'767EC4',10.8)
        E.pointer(c,*xy,2.52,contact(t,1036,28))
    return Plan(None,gui)

@cut(1066,'Read the new surface texture in Material Preview')
def texture(f,t):
    q=progress(t,1066,1107)
    a=follow(t,1066,1107,.35)
    p=replace(MAT,az=-43.+17.*a,el=11.+6.*q,roll=-16.+14.*a,
            aim=(-43.5,-21.35,25.9),dest=(1026.-122.*q,629.-120.*q),
            dist=111.+15.*a,span=17.+4.*q,rough=.43,tooth=1.96,
            swing=42.-91.*q,cavity=.51,grain=.007)
    return Plan(p,n=8,shutter=.38)

@cut(1107,'Match the ribs to the milled selector')
def knurl(f,t):
    q=progress(t,1107,1148)
    a=out(t,1107,1159,1.81)
    p=replace(MAT,az=24.-35.*q,el=13.+29.*a,roll=-5.+2.*q,
            aim=(33.,-5.,37.5),dest=(948.+32.*q,487.+45.*a),
            dist=134.-9.*q,span=31.+10.*a,swing=-34.+68.*q,
            cavity=.64,grain=.006)
    return Plan(p,n=9,shutter=.38)

def light(c,p,center,width_=76.8,hot=True,gizmo=False):
    """Project the emitting square, visible axis, center and background stem."""
    center=np.asarray(center)
    normal=center-vec(0.,-9.,2.)
    normal/=np.linalg.norm(normal)
    axis_x=np.cross((0.,0.,1.),normal)
    axis_x/=max(1.e-10,np.linalg.norm(axis_x))
    axis_y=np.cross(normal,axis_x)
    s=p.ui
    color='FFA028' if hot else '191919'
    corners=[p.project(center+.5*width_*(i*axis_x+j*axis_y))
             for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    q=p.project(center)
    base=p.project(center*vec(1.,1.,0.))
    E.line(c,*q,*base,'A71A1A1A',s*.69)
    E.dot(c,*base,1.77*s,'262626')
    E.poly(c,corners,None,color,1.05*s)
    line_end=p.project(center-normal*86.)
    E.line(c,*q,*line_end,color,.95*s)
    E.dot(c,*line_end,1.44*s,color)
    E.dot(c,*q,2.63*s,color,'212121',.79*s)
    for r in (6.25,11.7):
        for i in range(12):
            a=i*math.pi/6.
            E.line(c,q[0]+s*r*math.cos(a),q[1]+s*r*math.sin(a),
                   q[0]+s*r*math.cos(a+.232),q[1]+s*r*math.sin(a+.232),color,.74*s)
    if gizmo:
        for i in range(4):
            q0,q1=corners[i],corners[(i+1)%4]
            e0=(q1-q0)/np.linalg.norm(q1-q0)
            E.line(c,*q0,*(q0+e0*9.3*s),'B7FFFFFF',1.15*s)
            E.line(c,*q1,*(q1-e0*9.3*s),'B7FFFFFF',1.15*s)
    return q

@cut(1148,'Position a square Area light')
def light_set(f,t):
    q=progress(t,1148,1189)
    a=soft(t,1154,1180)
    p=replace(MAT,az=19.-11.*q,el=22.+3.*q,ui=1.84,
              aim=(-64.,-75.,59.),dest=(951.,597.),span=462.-20.*q,dist=733.,
              gridOpacity=.77,cavity=.57)
    key=(-171.+57.*a,-138.,144.)
    def gui(c):
        active=1154<=f<1181
        point=light(c,p,key,gizmo=not active)
        E.full_view(c,p,caption='Area')
        if active:
            delta=57.*soft(f,1154,1180)/32.
            A.live(c,p,f'Dx: {delta:.4f} m   Dy: 0 m   Dz: 0 m   ({delta:.4f} m)')
            A.moving(c,point+vec(4.,2.),1.92,contact(t,1153)+contact(t,1180))
        else:
            pt=point+vec(4.,2.)
            if f<1154:pt=bridge(t,1147,1154,point+vec(-107.,-54.),pt)
            if f>=1181:pt=curved(t,1181,1191,pt,(768.,356.),(859.,341.),(1167.,300.),soft)
            E.pointer(c,*pt,2.05,contact(t,1153)+contact(t,1180))
    return Plan(p,gui,n=6,shutter=.39,graphics=1)

def key_strength(t):
    return round(118.+672.*soft(t,1250,1291))
def studio(t):
    power=key_strength(t)
    return replace(LIT,key=power/790.,fill=.38,rim=.85,
                                                swing=-19.,leafLight=1.52)
def light_mode(f,t):
    q=progress(t,1189,1230)
    p=replace(MAT if f<1209 else studio(t),
              az=19.-18.*q,el=17.-5.*q,ui=2.21,
              aim=(0.,-7.,1.4),span=218.-11.*q,dist=302.,dest=(921.,604.))
    z=p.ui
    active=np.array((1920.-36.5*z,13.55*z))
    def gui(c):
        E.full_view(c,p,caption='Area',hover=3 if 1203<=f<1215 else -1,overlays=f<1209)
        if f<=1209:
            pos=curved(t,1188,1207,(1094.,276.),(1457.,229.),(1690.,45.),active,follow)
        else:
            pos=curved(t,1213,1236,active,(1843.,228.),(1643.,397.),(1653.,554.),smooth)
        E.pointer(c,*pos,2.04,contact(t,1209))
    return Plan(p,gui,n=7,shutter=.39,graphics=2)
cut(1189,'Inspect the light in Rendered view')(light_mode)
cut(1209,'Preview the unfilled shadow')(light_mode)

@cut(1230,'Bring the key up to 790 watts')
def power(f,t):
    q=progress(t,1230,1312)
    a=smooth(t,1230,1312)
    # Interpolated energy shapes the physical falloff while the displayed
    # power takes a single whole-frame reading.
    p=replace(studio(t),az=-28.+14.*q,el=20.-7.*a,aim=(0.,-5.,.8),ui=2.26,
              span=267.-10.*q,dest=(555.,533.),dist=326.-24.*a,
              key=(118.+672.*soft(t,1250,1291))/790.)
    def gui(c):
        x,y,z=1109.,6.,2.38
        active=1250<=f<1294
        E.properties(c,x,y,z,'Area',name='Area',power=key_strength(f),size=2.4,
                     hover=1245<=f<1299,drag=active)
        start=vec(x+249.*z,y+225.5*z)
        finish=vec(x+283.*z,start[1])
        if f<1250:pt=curved(t,1230,1249,(1667.,456.),(1693.,503.),(1715.,532.),start,follow)
        elif f<1294:pt=bridge(t,1250,1291,start,finish,soft)
        else:pt=curved(t,1294,1312,finish,(1768.,566.),(1557.,590.),(1321.,570.),soft)
        E.pointer(c,*pt,2.14,contact(t,1250,41),'slide' if active else 'arrow')
    return Plan(p,gui,n=7,shutter=.4,graphics=1)


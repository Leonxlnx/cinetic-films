"""Interaction details for the startup cube and optics modeling pass.

The title bar, current-axis status, toolbar, expanded Add menus, transform
guides and pointer all share a single 1920 × 1080 layout. Menu contents
follow 5.2.3's local bl_ui/space_view3d.py.
"""
from direction import *
from itertools import product

def dotted(c,a,b,width_,dash,pattern=('2B2B2B','C6C6C6')):
    delta=np.asarray(b)-np.asarray(a)
    length=float(np.linalg.norm(delta))
    if length<.1:return
    steps=max(1,int(math.ceil(length/dash)))
    for i in range(steps):
        aa=np.asarray(a)+delta*min(1.,i*dash/length)
        bb=np.asarray(a)+delta*min(1.,(i+1)*dash/length)
        E.line(c,*aa,*bb,pattern[i%len(pattern)],width_)
def handle(c,a,b,z,down=.5):
    dotted(c,a,b,z*.74,z*4.2)
    d=np.asarray(b)-np.asarray(a)
    angle=math.degrees(math.atan2(d[1],d[0]))
    E.pointer(c,*b,z,down,'slide',angle)
def moving(c,point,z,down=.5):
    # The 5.2 vector transform uses its native NSEW scroll cursor.
    E.icon(c,'cursor_nsew_scroll',*point,22.4*z*(1.-.055*down),'FFFFFF')
def angular(c,center,point,z):
    # Match the viewport's HLP_ANGLE transform guide. The arrow pair points
    # along the tangent of the turn at the cursor, rather than its radius.
    d=np.asarray(point)-np.asarray(center)
    angle=math.degrees(math.atan2(d[1],d[0]))
    dotted(c,center,point,z*.84,z*4.)
    E.start(c,*point,z);c.rotate(angle)
    for col,w in [('181818',3.65),('FFFFFF',1.80)]:
        for i in (-1.,1.):
            E.line(c,.6,5.*i,.6,14.*i,col,w)
            E.path(c,[(-4.,9.4*i),(.6,14.*i),(5.2,9.4*i)],col,w)
    E.finish(c)
def corner_markers(c,p):
    box=np.asarray(p.size)
    for signs in product([-1,1],repeat=3):
        q=box*np.array(signs)
        seen=np.any((np.asarray(p.position)-q)*np.array(signs)>1.e-6)
        if not seen:continue
        pos=p.project(q)
        E.dot(c,*pos,3.54*p.ui,'FF890F')
def axisguide(c,p,axis):
    color=('DD4C64','90C852','488ED5')[axis]
    d=np.zeros(3);d[axis]=23.
    center=p.project((0.,0.,0.))
    direction=p.project(d)-center
    delta=2320.*direction/max(np.linalg.norm(direction),1.e-6)
    E.line(c,*(center-delta),*(center+delta),'B7'+color,.86*p.ui)
def live(c,p,title):
    E.start(c,0.,0.,p.ui)
    E.box(c,0,0,1920/p.ui,28,'353535')
    E.label(c,12.5,13.4,title,12.3,'F2F2F2')
    E.finish(c)
def edit_gesture(c,p,axis,value,location,press=.62):
    E.clip(c,1.,28*p.ui,1918.,1079.-28*p.ui)
    origin=p.project((0.,0.,0.))
    if axis is not None:axisguide(c,p,axis)
    corner_markers(c,p)
    E.cursor3d(c,*origin,p.ui)
    E.finish(c)
    E.full_view(c,p,edit=True,caption='Cube')
    if axis is None:
        E.pointer(c,*location,1.96,press)
    else:
        status=f'Scale: {value:.4f} along global ' + 'XYZ'[axis]
        live(c,p,status)
        handle(c,origin,location,2.1,press)

# A group of two adjacent measured menus. The check for icons is strict
# because a missing built-in control should fail the proof, never disappear.
ADD_MAIN=[
 ('Search...','viewzoom',0),None,
 ('Mesh','outliner_ob_mesh',1),('Curve','outliner_ob_curve',1),
 ('Surface','outliner_ob_surface',1),('Metaball','outliner_ob_meta',1),
 ('Text','outliner_ob_font',0),('Point Cloud','outliner_ob_pointcloud',0),
 ('Volume','outliner_ob_volume',1),('Grease Pencil','outliner_ob_greasepencil',1),None,
 ('Armature','outliner_ob_armature',0),('Lattice','outliner_ob_lattice',1),None,
 ('Empty','outliner_ob_empty',1),('Image','outliner_ob_image',1),None,
 ('Light','outliner_ob_light',1),('Light Probe','outliner_ob_lightprobe',1),None,
 ('Camera','outliner_ob_camera',0),None,('Speaker','outliner_ob_speaker',0),None,
 ('Force Field','outliner_ob_force_field',1),None,
 ('Collection Instance','outliner_ob_group_instance',1)]
ADD_MESH=[
 ('Plane','mesh_plane',0),('Cube','mesh_cube',0),('Circle','mesh_circle',0),
 ('UV Sphere','mesh_uvsphere',0),('Ico Sphere','mesh_icosphere',0),
 ('Cylinder','mesh_cylinder',0),('Cone','mesh_cone',0),('Torus','mesh_torus',0),None,
 ('Grid','mesh_grid',0),('Monkey','mesh_monkey',0)]
def menu_geometry(items,pitch=19.,split=6.5):
    positions={}
    y=4.
    for item in items:
        if item is None:y+=split
        else:positions[item[0]]=y+.5*pitch;y+=pitch
    return y+4.,positions
def menu(c,x,y,items,w,hover='',pitch=19.,split=6.5):
    E.start(c,x,y)
    h,positions=menu_geometry(items,pitch,split)
    E.shadow(c,0,0,w,h,4.2,5.9,'9C000000',3.3)
    E.box(c,0,0,w,h,'1B1B1B',4.2,'101010',.65)
    v=4.
    for item in items:
        if item is None:
            E.line(c,8,v+split/2,w-8,v+split/2,'414141',.73)
            v+=split
            continue
        label,key,arrow=item
        hot=label==hover
        if hot:E.box(c,4,v+.4,w-8,pitch-.8,E.ACTIVE,3)
        if key:E.icon(c,key,17,v+pitch*.5,15.2,'F8F8F8' if hot else 'CDCDCD')
        color_='FFFFFF' if hot else E.PRIMARY
        E.label(c,31,v+pitch*.5,label,11.9,color_)
        if isinstance(arrow,str):E.label(c,w-12,v+pitch*.5,arrow,11.45,'D9E7F7' if hot else '9C9C9C',1.)
        elif arrow:E.down(c,w-13,v+pitch*.5,3.35,color_,-90,1.15)
        v+=pitch
    E.finish(c)
    return positions
ADD_X=169.+width('View',11.6)+width('Select',11.6)+30
ADD_MX=ADD_X-10.
ADD_MY=26.
ADD_MW=182.
ADD_TX=ADD_MX+ADD_MW-3.
ADD_TY=ADD_MY+menu_geometry(ADD_MAIN)[1]['Mesh']-13.5
ADD_TW=146.
def add_menu(c,p,main,child,hover):
    E.start(c,0,0,p.ui)
    E.box(c,ADD_X-7,3,width('Add',11.6)+14,21,'545454',3)
    E.label(c,ADD_X,13.3,'Add',11.6)
    if main:menu(c,ADD_MX,ADD_MY,ADD_MAIN,ADD_MW,'Mesh' if child or hover=='Mesh' else '')
    if child:menu(c,ADD_TX,ADD_TY,ADD_MESH,ADD_TW,hover)
    E.finish(c)
def add_at(key):
    if key=='Add':return vec(ADD_X+13.,13.)
    if key=='Mesh':return vec(ADD_MX+88.,ADD_MY+menu_geometry(ADD_MAIN)[1][key])
    return vec(ADD_TX+102.,ADD_TY+menu_geometry(ADD_MESH)[1][key])
def add_targets(z):
    return {k:add_at(k)*z for k in ['Add','Mesh','Cylinder']}

def operation(c,p,title,settings,hot=-1):
    """The actual lower-left Adjust Last Operation panel."""
    z=p.ui*1.1
    w=288.
    h=32.+len(settings)*22.
    E.start(c,12.,1065.-h*z,z)
    E.shadow(c,0,0,w,h,4.,4.,'59000000',1.)
    E.box(c,0,0,w,h,'F2313131',3.,'181818',.84)
    E.box(c,0,0,w,24.,'292929',3.)
    E.down(c,10.,12.,3.)
    E.label(c,21.,12.,title,12.1,'FFFFFF')
    for i,(tag,value) in enumerate(settings):
        yy=36.+i*22.
        E.label(c,126.,yy,tag,11.6,E.PRIMARY,1)
        E.number(c,134.,yy-9.,142.,value,h=18,hover=hot==i)
    E.finish(c)


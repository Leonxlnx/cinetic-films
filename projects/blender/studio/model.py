"""Build the native, editable scene in an isolated Blender 5.2 process.

This program never opens a file from the user's session. It starts with the
factory Cube, camera and lamp. The same millimetre profiles feed the animated
editor plates. A local Array asset is instanced by the grip, and the nine
diaphragm leaves have individual animateable pivots.
"""
from pathlib import Path
import argparse, sys, os, math, json, time, warnings, hashlib
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'studio'))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Euler
from math import sin,cos,radians,pi
import camera as ca

if not bpy.app.background or '--factory-startup' not in sys.argv:
    raise RuntimeError('Use native.py from the queued rebuild instructions')
if bpy.app.version[:2]!=(5,2):raise RuntimeError('This project targets Blender 5.2 LTS')
ap=argparse.ArgumentParser()
ap.add_argument('--dest',default='frames/source.blend')
ap.add_argument('--photography',default='')
ap.add_argument('--plain',action='store_true',help='Write an uncompressed project for the portable file checks')
ap.add_argument('--still',default='')
ap.add_argument('--width',type=int,default=800)
ap.add_argument('--samples',type=int,default=8)
ap.add_argument('--frame',type=int,default=38)
ap.add_argument('--look',choices=('agx','neutral'),default='neutral')
args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])

def destination(s,ext):
    p=(P/s).resolve()
    if not p.is_relative_to(P) or p.suffix!=ext:raise ValueError(s)
    p.parent.mkdir(parents=True,exist_ok=True)
    return p

def V(v):return Vector(v)/32
def focus(obj,pt):
    obj.rotation_euler=(V(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def relink(o,coll):
    for c in list(o.users_collection):c.objects.unlink(o)
    coll.objects.link(o)
    return o

SC=bpy.context.scene
SC.name='Aperture'
SC.frame_start=1
SC.frame_end=96
SC.render.fps=60
SC.render.fps_base=1.
SC.render.engine='CYCLES'
SC.render.resolution_x=1920
SC.render.resolution_y=1080
SC.render.resolution_percentage=100
SC.render.image_settings.file_format='PNG'
SC.render.image_settings.color_mode='RGB'
SC.render.filepath='//frames/optics_'
SC.render.use_persistent_data=False
SC.cycles.samples=48
SC.cycles.use_denoising=True
SC.cycles.device='CPU'
SC.cycles.max_bounces=6
SC.cycles.glossy_bounces=4
SC.cycles.diffuse_bounces=2
SC.cycles.transparent_max_bounces=12
if hasattr(SC.cycles,'denoising_use_gpu'):SC.cycles.denoising_use_gpu=False
SC.camera.data.lens=57.
SC.view_settings.view_transform='AgX'
SC.view_settings.look='AgX - Medium High Contrast'
SC.view_settings.exposure=-.08
if args.look=='neutral':
    SC.view_settings.look='None'
    SC.view_settings.view_transform='Khronos PBR Neutral'
    SC.view_settings.exposure=-1.04
SC['Design']='P28, a fictional pocket camera'
SC['Scale']='One Blender unit models 32 mm, enlarged for viewport editing.'
SC['Animation']='Play frames 1–96. Iris.01 drives all nine leaves with its local Y rotation.'
SC['Source']='Aperture • independent Blender 5.2.3 LTS motion study'
SC.unit_settings.system='METRIC'

def group(name):
    c=bpy.data.collections.new(name)
    SC.collection.children.link(c)
    return c
SHELL=group('Housing')
OPTICS=group('Optics')
IRIS=group('Iris')
DETAILS=group('Controls')
MOVES=group('Motion')
STAGE=group('Studio')
if SC.world is None:SC.world=bpy.data.worlds.new('Studio bounce')
if not SC.world.node_tree:SC.world.use_nodes=True
world=SC.world.node_tree.nodes.get('Background')
world.inputs[0].default_value=(.51,.56,.63,1.)
world.inputs[1].default_value=.31
atlas=bpy.data.images.load(str(P/'source'/'markings.png'),check_existing=True)
atlas.name='P28 • engraved marks'
atlas.colorspace_settings.name='Non-Color'
atlas.filepath_raw='//markings.png'
pixels=(P/'source'/'markings.png').read_bytes()
atlas.pack(data=pixels,data_len=len(pixels))
for item in atlas.packed_files:
    if item.filepath!='//markings.png':item.filepath='//markings.png'
if not atlas.packed_file:raise RuntimeError('Missing P28 markings')

materials={}
def add_node(t,typ,x,y,tag=''):
    q=t.nodes.new(typ);q.location=(x,y)
    if tag:q.label=tag
    return q
def mat(index,tag=0,param=0):
    text,html,rough,metal,fin=ca.PALETTE[index]
    kind=tag if tag in (ca.FRONT_INK,ca.MODE_INK,ca.SHELL_INK) else 0
    key=(index,kind,int(param) if fin in (15,17) else 0)
    if key in materials:return materials[key]
    label=text
    if kind:label+=' • markings'
    if fin in (15,17):label+=f' {int(param)+1:02d}'
    material=materials[key]=bpy.data.materials.new(label)
    if not material.node_tree:material.use_nodes=True
    material.roughness=rough
    material.metallic=metal
    material.diffuse_color=(*ca.linear(html),1.)
    tree=material.node_tree
    bs=tree.nodes['Principled BSDF']
    bs.location=(20.,260.)
    out=tree.nodes['Material Output']
    out.location=(409,219)
    base=tuple(ca.linear(html))
    if fin==17:
        base=tuple(v*(.53+.56*(.5+.5*cos(param*2*pi/9))) for v in base)
    bs.inputs['Base Color'].default_value=(*base,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if fin==17:
        bs.inputs['Emission Color'].default_value=(.039,.061,.084,1.)
        bs.inputs['Emission Strength'].default_value=.79+1.12*(.5+.5*cos(param*2*pi/9))
    if fin in (3,1):
        uv=add_node(tree,'ShaderNodeTexCoord',-840,-180)
        n=add_node(tree,'ShaderNodeTexNoise',-631,-180,'Moulded surface')
        n.inputs['Scale'].default_value=290. if fin==3 else 470.
        n.inputs['Detail'].default_value=2.
        tree.links.new(uv.outputs['Object'],n.inputs['Vector'])
        bump=add_node(tree,'ShaderNodeBump',-290,-178)
        bump.inputs['Strength'].default_value=.145 if fin==3 else .069
        bump.inputs['Distance'].default_value=.00040 if fin==3 else .00019
        tree.links.new(n.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    if fin==15:
        bs.inputs['Metallic'].default_value=.52
        bs.inputs['Base Color'].default_value=(.027,.073,.135,1.)
        tr=add_node(tree,'ShaderNodeBsdfTransparent',0,520,'Optical path')
        tr.inputs[0].default_value=(.966,.995,1.,1.)
        mix=add_node(tree,'ShaderNodeMixShader',398,405)
        mix.inputs[0].default_value=.117 if param==0 else .060
        tree.links.new(tr.outputs[0],mix.inputs[1])
        tree.links.new(bs.outputs[0],mix.inputs[2])
        out.location=(670.,350.)
        tree.links.new(mix.outputs[0],out.inputs[0])
    if fin==25:
        bs.inputs['Emission Color'].default_value=(*base,1.)
        # The indicator warms as the outer sleeve takes up its first 0.45 mm.
        for f,on in [(1,0.),(2,.12),(3,.56),(4,.93),(5,1.)]:
            blank=(.016,.019,.022)
            bs.inputs['Base Color'].default_value=(*(u+(v-u)*on for u,v in zip(blank,base)),1.)
            bs.inputs['Emission Strength'].default_value=.38*on
            for key in ('Base Color','Emission Strength'):
                bs.inputs[key].keyframe_insert(data_path='default_value',frame=f,group='Power')
    if kind:
        tex=add_node(tree,'ShaderNodeTexImage',-750,420,'P28 plate')
        tex.image=atlas;tex.extension='EXTEND';tex.interpolation='Linear'
        mix=add_node(tree,'ShaderNodeMixRGB',-280,397,'Silk screen')
        mix.inputs[1].default_value=(*base,1.)
        mix.inputs[2].default_value=(.83,.81,.76,1.) if kind!=ca.SHELL_INK else (.009,.014,.016,1.)
        tree.links.new(tex.outputs['Color'],mix.inputs[0])
        tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
    return material

# The default cube really is the original Blender mesh.
cube=bpy.data.objects['Cube']
relink(cube,SHELL)
cube.data.transform(Matrix.Diagonal((*[v/64 for v in ca.BODY],1.)))
cube.data.materials.clear()
cube.data.materials.append(mat(ca.M['Chalk']))
bev=cube.modifiers.new(name='Bevel',type='BEVEL')
bev.width=ca.RADIUS/32
bev.segments=12
bev.limit_method='ANGLE'
bev.harden_normals=True
bev.affect='EDGES'
for po in cube.data.polygons:po.use_smooth=True
norm=cube.modifiers.new(name='Weighted corner normals',type='WEIGHTED_NORMAL')
norm.keep_sharp=True
cube['Body size in mm']='112 × 31.5 × 68'
def empty(name,loc,coll=MOVES):
    o=bpy.data.objects.new(name,None)
    coll.objects.link(o)
    o.empty_display_type='PLAIN_AXES'
    o.empty_display_size=.055
    o.hide_render=True
    o.location=V(loc)
    return o
def action(obj,what,i,knots):
    for frame,val in knots:
        getattr(obj,what)[i]=val
        obj.keyframe_insert(data_path=what,index=i,frame=frame,group='Object Transforms')
    act=obj.animation_data.action
    act.name=obj.name+'Action'
    return obj
def curves(obj):
    data=obj.animation_data
    act=data.action
    if hasattr(act,'fcurves'):return list(act.fcurves)
    return list(act.layers[0].strips[0].channelbag(data.action_slot).fcurves)
mode=empty('Mode',ca.DIAL)
outer=empty('Stage one',ca.LENS)
focus_ring=empty('Focus ring',ca.LENS)
front=empty('Front cell',ca.LENS)
shutter=empty('Release',ca.TRIGGER)
action(front,'location',1,[(1,0.),(24,-11.85/32),(37,-(ca.SLIDE_A+ca.SLIDE_B)/32)])
action(outer,'location',1,[(1,0.),(24,-ca.SLIDE_A/32)])
action(focus_ring,'rotation_euler',1,[(1,0.),(33,-radians(27.5)),(47,-radians(24.))])
action(mode,'rotation_euler',2,[(1,0.),(7,0.),(22,radians(45.))])
action(shutter,'location',2,[(1,0.),(45,0.),(50,-.42/32),(54,-1.03/32),(57,-1.03/32),(66,0.)])
parents={ca.MODE:mode,ca.OUTER:outer,ca.FOCUS:focus_ring,ca.INNER:front,ca.BUTTON:shutter}
centers={ca.MODE:ca.DIAL,ca.OUTER:ca.LENS,ca.FOCUS:ca.LENS,ca.INNER:ca.LENS,ca.BUTTON:ca.TRIGGER}
leaves=[]
ribs=[]
for part in ca.camera():
    if part.feature==ca.HOUSING:continue
    first_rib=part.name.startswith('Rib ')
    if first_rib and part.param>0:continue
    name=part.name
    if first_rib:name='Rib'
    isleaf=part.feature==ca.APERTURE
    if isleaf:name=f'Iris.{int(part.param)+1:02d}'
    objmesh=bpy.data.meshes.new(name)
    obj=bpy.data.objects.new(name,objmesh)
    coll=IRIS if isleaf else SHELL if part.phase<3. else OPTICS if part.phase<7 else DETAILS
    coll.objects.link(obj)
    origin=np.asarray(centers.get(part.move,part.p.mean(axis=0)))
    if isleaf:
        a=2*pi*part.param/ca.NBLADES
        origin=np.asarray(ca.LENS)+np.asarray((14.75*cos(a),-19.02,14.75*sin(a)))
        obj.parent=front
        obj.location=V(origin-np.asarray(ca.LENS))
        if not leaves:
            action(obj,'rotation_euler',1,[(1,0.),(47,0.),(56,-radians(31.5)),(59,-radians(31.5)),(72,0.)])
            obj['Control']='Y rotation drives the complete diaphragm. Range 0 to −31.5 degrees.'
        else:
            follower=obj.constraints.new('COPY_ROTATION')
            follower.name='Follow Iris.01'
            follower.target=leaves[0]
            follower.owner_space='LOCAL'
            follower.target_space='LOCAL'
            follower.use_x=False;follower.use_y=True;follower.use_z=False
        leaves.append(obj)
    elif part.move in parents:
        obj.parent=parents[part.move]
        obj.location=(0,0,0)
    else:obj.location=V(origin)
    # Quads and the machining normals stay editable. Vertex positions for
    # periodic seams coincide to within floating-point precision.
    pts=(part.p-origin)/32.
    objmesh.from_pydata(pts.tolist(),[],part.quads.tolist())
    objmesh.update()
    objmesh.polygons.foreach_set('use_smooth',np.ones(len(part.quads),dtype=bool))
    objmesh.normals_split_custom_set_from_vertices(part.n.tolist())
    if part.label:
        uvdata=ca.ink_uv(part)
        uvdata[:,1]=1.-uvdata[:,1]
        uv=objmesh.uv_layers.new(name='Markings')
        uv.data.foreach_set('uv',np.ascontiguousarray(uvdata[part.quads].ravel(),dtype='f4'))
    objmesh.materials.append(mat(part.mat,part.feature,part.param))
    if first_rib:ribs.append(obj)
# Print on the original front surface, without a raised nameplate.
def print_mark():
    m=bpy.data.meshes.new('P28 print')
    verts=[V((x,-15.752,z)) for x,z in [(34.8,-25.5),(51.6,-25.5),(51.6,-15.3),(34.8,-15.3)]]
    m.from_pydata(verts,[],[[0,1,2,3]])
    m.update()
    uv=m.uv_layers.new(name='Markings')
    for i,pt in enumerate(verts):
        x,y,z=pt*32.
        uv.data[i].uv=(.25+(x-43.2)/40.,.25+(z+20.4)/40.)
    m.materials.append(mat(ca.M['Chalk'],ca.SHELL_INK))
    SHELL.objects.link(bpy.data.objects.new('P28 print',m))
print_mark()

# Install the actual bundled 5.2 Array modifier on the first rib.
source=Path(bpy.app.binary_path).parent/'5.2'/'datafiles'/'assets'/'nodes'/'geometry_nodes_essentials.blend'
with bpy.data.libraries.load(str(source),assets_only=True,link=False) as (available,loaded):
    loaded.node_groups=['Array']
# A portable copy keeps the standard Essentials behavior without storing
# an asset library or its installation path. The asset license is CC0.
local_groups={}
def local_copy(old):
    if old in local_groups:return local_groups[old]
    new=old.copy()
    local_groups[old]=new
    if new.asset_data:new.asset_clear()
    new.use_fake_user=False
    for node in new.nodes:
        if node.type=='GROUP' and node.node_tree:node.node_tree=local_copy(node.node_tree)
    return new
original_array=loaded.node_groups[0]
group=local_copy(original_array)
for old in list(local_groups):
    if old.asset_data:old.asset_clear()
    old.use_fake_user=False
    if old.users==0:bpy.data.node_groups.remove(old)
group.name='Array'
arr=ribs[0].modifiers.new(name='Array',type='NODES')
arr.node_group=group
arr.properties.inputs.Socket_5.value=ca.NGRIP
arr.properties.inputs.Socket_21.value=[1.075/.725,0.,0.]
arr.properties.inputs.Socket_38.value=True
ribs[0].update_tag()
bpy.context.view_layer.update()
rib_eval=ribs[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
ratio=len(rib_eval.data.vertices)/len(ribs[0].data.vertices)
print('Verified grip array',ratio,'copies. Span mm:',round(rib_eval.dimensions.x*32,3),flush=True)
if abs(ratio-ca.NGRIP)>.02:raise ValueError('Array did not evaluate correctly')

def area(name,pt,power,width,height,colour=(1,1,1),obj=None):
    if obj is None:
        data=bpy.data.lights.new(name,'AREA')
        obj=bpy.data.objects.new(name,data)
        STAGE.objects.link(obj)
    else:relink(obj,STAGE)
    obj.name=name
    obj.data.name=name
    obj.data.type='AREA'
    obj.location=V(pt)
    obj.data.energy=power
    obj.data.shape='SQUARE' if width==height else 'RECTANGLE'
    obj.data.size=width
    if width!=height:obj.data.size_y=height
    obj.data.color=colour
    focus(obj,(0.,-9.,2.))
    return obj

area('Area',(-114.,-138.,144.),790.,2.4,2.4,(1.,.959,.913),bpy.data.objects['Light'])
area('Strip',(131.,-64.,70.),385.,1.4,5.1,(.866,.919,1.))
area('Top return',(-22.,80.,144.),640.,5.4,1.22,(.882,.932,1.))
area('Optical slip',(-79.,-148.,6.),67.,1.9,.26,(.867,.923,1.))
returner=area('Paper return',(0.,214.,101.),539.,11.4,6.6,(.971,.978,1.))
focus(returner,(0.,298.,-34.4))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-34.346/32))
ground=bpy.context.object
ground.name='Seamless'
ground.data.name='Seamless'
relink(ground,STAGE)
paper=bpy.data.materials.new('Paper')
if not paper.node_tree:paper.use_nodes=True
bs=paper.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value=(*ca.linear('E7E5E1'),1.)
bs.inputs['Roughness'].default_value=.68
paper.diffuse_color=(*ca.linear('E7E5E1'),1.)
ground.data.materials.append(paper)
cam=relink(SC.camera,STAGE)
def shoot(frame,az,el,span,d):
    pt=np.asarray((0.,-6.,0.))
    t=radians(az);e=radians(el)
    cam.location=V(pt+d*np.asarray((sin(t)*cos(e),-cos(t)*cos(e),sin(e))))
    focus(cam,pt)
    cam.data.lens=36*d/span
    cam.keyframe_insert(data_path='location',frame=frame,group='Camera path')
    cam.keyframe_insert(data_path='rotation_euler',frame=frame,group='Camera path')
    cam.data.keyframe_insert(data_path='lens',frame=frame)
shoot(1,35.,23.,212.,320.)
shoot(38,18.,15.,204.,304.)
shoot(96,-19.,12.,203.,300.)
for name,frame in [('Home',1),('Open',37),('Shutter',56),('Clear',72)]:
    SC.timeline_markers.new(name,frame=frame)

tracks={'outer':(outer,-32.),'cell':(front,-32.),'focus':(focus_ring,-180./pi),
        'dial':(mode,180./pi),'trigger':(shutter,-32.),'iris':(leaves[0],-180./pi)}
motion={}
for k,(obj,scale) in tracks.items():
    fc=curves(obj)[0]
    motion[k]=dict(path=fc.data_path,index=fc.array_index,nativeScale=scale,
                   keys=[dict(frame=round(p.co.x),value=p.co.y*scale,
                              left=[p.handle_left.x,p.handle_left.y*scale],
                              right=[p.handle_right.x,p.handle_right.y*scale]) for p in fc.keyframe_points],
                   samples=[round(fc.evaluate(1+i/8)*scale,7) for i in range(95*8+1)])
for j,(x,y) in enumerate(zip(motion['cell']['samples'],motion['outer']['samples'])):
    if x-y<-.001 or x-y>ca.SLIDE_B+.001:raise ValueError(('Invalid telescopic travel',j,x,y))
(P/'source'/'native-motion.json').write_text(json.dumps(motion,indent=2))

def camera_samples():
    values={}
    for c in curves(cam):values[c.data_path,c.array_index]=c
    lens=curves(cam.data)[0]
    path=[]
    for i in range(95*8+1):
        f=1.+i/8.
        position=Vector([values['location',k].evaluate(f)*32. for k in range(3)])
        orient=Euler([values['rotation_euler',k].evaluate(f) for k in range(3)],'XYZ').to_matrix()
        radial=orient@Vector((0.,0.,1.))
        xaxis=orient@Vector((1.,0.,0.))
        az=math.atan2(radial.x,-radial.y)
        el=math.asin(radial.z)
        right=Vector((cos(az),sin(az),0.))
        up=radial.cross(right)
        roll=math.atan2(xaxis.dot(up),xaxis.dot(right))
        dist=(position-Vector((0.,-6.,0.))).length
        aim=position-dist*radial
        span=dist*cam.data.sensor_width/lens.evaluate(f)
        path.append([round(x,7) for x in [*map(math.degrees,(az,el,roll)),*list(aim),dist,span]])
    return path
(P/'source'/'native-camera.json').write_text(json.dumps(camera_samples()))

# Verify the actual blade constraints in the dependency graph before saving.
receipt=dict(version=bpy.app.version_string,build=bpy.app.build_hash.decode(),
             path='Aperture',frames=[1,96],fps=60,objects=len(SC.objects),
             material_count=len(materials),array_copies=ratio,
             grip_srgb='F65A18',area_watts=bpy.data.lights['Area'].energy,
             exposure=SC.view_settings.exposure,color_transform=SC.view_settings.view_transform,
             array_span_mm=round(rib_eval.dimensions.x*32,5),
             packed=bool(atlas.packed_file),bevel=dict(width=bev.width,segments=bev.segments),
             controller=leaves[0].name,followers=len(leaves)-1,shutter={})
for f in [1,37,47,51,56,59,66,72,96]:
    SC.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    names=[o.name for o in leaves]
    degrees=[round(math.degrees(o.evaluated_get(dg).matrix_local.to_euler().y),5) for o in leaves]
    if max(degrees)-min(degrees)>.0005:raise ValueError((f,degrees))
    expected=-motion['iris']['samples'][8*(f-1)]
    if abs(degrees[0]-expected)>.0005:raise ValueError((f,degrees,expected))
    receipt['shutter'][f]=dict(y_degrees=degrees[0],verified=len(degrees))
if args.photography:
    import linked
    receipt['photography']=linked.install(SC,P/args.photography)
SC.frame_set(args.frame)
(P/'source'/'native-receipt.json').write_text(json.dumps(receipt,indent=2))
print('Checked the optical path and all nine blade pivots',flush=True)
for ws in bpy.data.screens:
    for a in ws.areas:
        if a.type=='VIEW_3D' and ws.name=='Layout':
            space=a.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=8.
            space.overlay.show_overlays=False
            space.shading.type='SOLID'
            space.shading.show_cavity=True
            space.shading.cavity_type='BOTH'
            space.shading.color_type='MATERIAL'
for obj in list(bpy.context.selected_objects):obj.select_set(False)
leaves[0].select_set(True)
bpy.context.view_layer.objects.active=leaves[0]
# Empty factory collection is retained only before scene initialization.
default=bpy.data.collections.get('Collection')
if default and not len(default.objects):bpy.data.collections.remove(default)
SC.frame_set(args.frame)
print('Native scene',bpy.app.version_string,len(SC.objects),'objects,',len(leaves),'diaphragm blades,',len(materials),'materials',flush=True)
if args.dest:
    dest=destination(args.dest,'.blend')
    if dest.exists():raise FileExistsError(dest)
    print('Packed images',[(im.name,im.filepath_raw,im.size[:]) for im in bpy.data.images if im.packed_file],flush=True)
    print('Libraries',len(bpy.data.libraries),'texts',len(bpy.data.texts),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=not args.plain,
        copy=args.plain,check_existing=False,relative_remap=False)
if args.still:
    out=destination(args.still,'.png')
    SC.render.resolution_x=args.width
    SC.render.resolution_y=round(args.width*9/16)
    SC.cycles.samples=args.samples
    SC.render.filepath=str(out)
    bpy.ops.render.render(write_still=True)
    print('Cycles still',out,flush=True)


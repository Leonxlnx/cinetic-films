"""Link the P28 meshes into the photographer's second Blender scene.

This module runs only while building the project. Its result has ordinary
Blender objects, F-curves and constraints. The file itself contains no
embedded script or driver.
"""
from pathlib import Path
import math,sys,json,hashlib
import bpy
import numpy as np
from mathutils import Vector,Matrix,Euler
from math import radians
import camera as ca

P=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def select_curves(owner):
    ad=owner.animation_data
    act=ad.action
    if hasattr(act,'fcurves'):return list(act.fcurves)
    return list(act.layers[0].strips[0].channelbag(ad.action_slot).fcurves)

class Keys:
    """One operation per scalar channel. Keep physical cuts on whole frames."""
    def __init__(self,markers):
        self.hard={k['scene']-1 for k in markers[1:]}
        self.n=0
        self.channels=0
    def write(self,owner,path,values,index=-1,group='Photography',sparse=True):
        values=list(map(float,values))
        if not values or not all(math.isfinite(x) for x in values):raise ValueError(path)
        keys=[]
        for i,v in enumerate(values):
            prev=values[max(i-1,0)];nxt=values[min(i+1,len(values)-1)]
            if sparse and 0<i<len(values)-1 and i+1 not in self.hard and i not in self.hard:
                if abs(prev-v)<1.e-9 and abs(nxt-v)<1.e-9:continue
            keys.append((i+1,v))
        if not owner.keyframe_insert(data_path=path,index=index,frame=1,group=group):
            raise ValueError((owner.name,path,index))
        fc=next((x for x in select_curves(owner)
                 if x.data_path==path and x.array_index==max(0,index)),None)
        if fc is None:raise ValueError(('Channel',owner.name,path,index))
        if len(fc.keyframe_points)!=1:raise ValueError(('Initial curve',path,len(fc.keyframe_points)))
        fc.keyframe_points.add(count=len(keys)-1)
        fc.keyframe_points.foreach_set('co',np.asarray(keys,dtype='f4').ravel())
        for pt,(f,v) in zip(fc.keyframe_points,keys):
            pt.interpolation='CONSTANT' if f in self.hard else 'LINEAR'
        fc.update()
        self.n+=len(keys);self.channels+=1
    def vector(self,owner,path,values,group='Photography',sparse=True):
        for i,a in enumerate(np.asarray(values).T):self.write(owner,path,a,i,group,sparse)
    def transform(self,owner,points,angles):
        self.vector(owner,'location',points,'Camera path')
        self.vector(owner,'rotation_euler',angles,'Camera path')

def copy_stage(parent):
    n=len(parent.objects)
    other=parent.copy()
    other.name='Photography'
    # The factory background window stays on Aperture. An independent
    # scene copy has no user in any window until opened for the first time.
    other.use_fake_user=True
    if other.users<1:raise RuntimeError('Photography must survive a headless save')
    other['Animation']='Frames 1–655. Add 1965 for the zero-based frame number in the film.'
    other['Coverage']='Ten takes with baked cameras, focus, mechanism and a Cycles interpretation of the lights.'
    other['Control']='Shot • Iris.01 drives all nine blades on this take.'
    other['Note']='Shared mesh data. Independent object transforms. The film uses a separate studio renderer.'
    other.render.filepath='//frames/photography_'
    other.frame_start=1;other.frame_end=655
    other.frame_preview_start=1;other.frame_preview_end=655
    other.camera=None
    other.world=parent.world.copy()
    other.world.name='Stage • graphite'
    if other.world.node_tree:
        other.world.node_tree.nodes['Background'].inputs[1].default_value=.22
    for m in list(other.timeline_markers):other.timeline_markers.remove(m)
    for c in list(other.collection.children):other.collection.children.unlink(c)
    for o in list(other.collection.objects):other.collection.objects.unlink(o)
    if len(parent.objects)!=n:raise RuntimeError('Source scene changed unexpectedly')
    copies={}
    groups={}
    for col in parent.collection.children:
        layer=bpy.data.collections.new('Shot • '+col.name)
        other.collection.children.link(layer)
        groups[col.name]=layer
        for obj in col.objects:
            if obj.name in copies:
                layer.objects.link(copies[obj.name]);continue
            shot=obj.copy()
            shot.animation_data_clear()
            shot.name='Shot • '+obj.name
            if obj.type in ('CAMERA','LIGHT'):
                shot.data=obj.data.copy()
                shot.data.animation_data_clear()
                shot.data.name=shot.name
            layer.objects.link(shot)
            copies[obj.name]=shot
    if len(copies)!=n:raise RuntimeError(('Objects outside groups',len(copies),n))
    for src,shot in copies.items():
        old=parent.objects[src]
        if old.parent:shot.parent=copies[old.parent.name]
        for c in shot.constraints:
            if c.type=='COPY_ROTATION':
                c.target=copies['Iris.01']
                c.name='Follow Shot • Iris.01'
    copies['Iris.01']['Control']='Local Y rotation of the diaphragm from 0 to −31.5 degrees.'
    other.camera=copies[parent.camera.name]
    return other,copies,groups

def override_material(obj,label):
    slot=obj.material_slots[0]
    m=slot.material.copy()
    slot.link='OBJECT'
    slot.material=m
    m.name=label
    m.animation_data_clear()
    m.node_tree.animation_data_clear()
    return m,m.node_tree.nodes['Principled BSDF']

def power_light(copies,keys,frame):
    pilot,bs=override_material(copies['Pilot • lens'],'Shot • power')
    active=np.array([k['state']['outer'] for k in frame])
    on=np.clip((active-.05)/.40,0.,1.)
    on*=on*(3.-2.*on)
    cf=np.asarray(ca.linear('2FF6CE'))
    low=np.asarray([.016,.019,.022])
    rgb=(cf-low)[None,:]*on[:,None]+low
    for i in range(3):
        data=bs.inputs['Base Color'].path_from_id('default_value')
        keys.write(pilot.node_tree,data,rgb[:,i],i,'Indicator')
    data=bs.inputs['Emission Strength'].path_from_id('default_value')
    keys.write(pilot.node_tree,data,.38*on,-1,'Indicator')

def install_lights(scene,copies,groups,keys,records):
    ground,bs=override_material(copies['Seamless'],'Graphite table')
    base=(*ca.linear('34363A'),1.)
    bs.inputs['Base Color'].default_value=base
    ground.diffuse_color=base
    bs.inputs['Metallic'].default_value=.09
    bs.inputs['Roughness'].default_value=.31
    ring=bpy.data.lights.new('Rail light','AREA')
    rail=bpy.data.objects.new('Rail light',ring)
    groups['Studio'].objects.link(rail)
    ring.color=(.866,.971,1.)
    ring.shape='RECTANGLE'
    ring.size=17.4/32.;ring.size_y=196./32.
    orient=Matrix(((.979795897,0.,.20),(-.20,0.,.979795897),(0.,-1.,0.))).transposed()
    rail.rotation_euler=orient.to_euler('XYZ')
    row=[r['lights'] for r in records]
    keys.write(rail,'location',[(-217.+438.*k['strip'])/32. for k in row],0,'Travel')
    rail.location.y=-171./32.;rail.location.z=46./32.
    keys.write(ring,'energy',[510.*k['power'] for k in row],group='Strip')
    key=copies['Area']
    points=[Vector((-114.+k['swing']*.90,-138.,144.))/32. for k in row]
    rotations=[(Vector((0.,-9.,2.))/32.-v).to_track_quat('-Z','Y').to_euler('XYZ') for v in points]
    keys.transform(key,points,rotations)
    keys.write(key.data,'energy',[790.*k['key']*(.13+.87*k['opening']) for k in row],group='Key')
    keys.write(copies['Strip'].data,'energy',[385.*k['fill']/.454 for k in row],group='Fill')
    keys.write(copies['Top return'].data,'energy',[640.*k['rim'] for k in row],group='Rim')
    keys.write(copies['Optical slip'].data,'energy',[52.+750.*k['flash'] for k in row],group='Catchlight')
    copies['Paper return'].data.energy=168.

def install_camera(cam,keys,records):
    rows=[k['view'] for k in records]
    camera=cam.data
    camera.type='PERSP'
    camera.sensor_fit='HORIZONTAL';camera.sensor_width=36.
    camera.clip_start=.025;camera.clip_end=160.
    camera.dof.use_dof=True
    camera.dof.aperture_blades=9
    camera.dof.aperture_rotation=.38
    cam.rotation_mode='XYZ'
    angles=[]
    for i,row in enumerate(rows):
        rot=Matrix(row['axes']).transposed()
        if abs(rot.determinant()-1.)>.0001:raise ValueError(rot)
        if not angles or i in keys.hard:angles.append(rot.to_euler('XYZ'))
        else:angles.append(rot.to_euler('XYZ',angles[-1]))
    keys.transform(cam,[k['pos'] for k in rows],angles)
    keys.write(camera,'lens',[k['lens'] for k in rows],group='Lens')
    keys.write(camera,'shift_x',[k['shift'][0] for k in rows],group='Lens')
    keys.write(camera,'shift_y',[k['shift'][1] for k in rows],group='Lens')
    keys.write(camera,'dof.focus_distance',[k['focus'] for k in rows],group='Focus')
    keys.write(camera,'dof.aperture_fstop',[k['fstop'] for k in rows],group='Focus')

def install(parent,path):
    path=Path(path).resolve()
    if not path.is_relative_to(P/'source') or path.suffix!='.json':raise ValueError(path)
    data=json.loads(path.read_text(encoding='utf-8-sig'))
    if len(data['frames'])!=655:raise ValueError('Coverage length')
    if digest(P/'source'/'native-motion.json')!=data['source_motion']:
        raise RuntimeError('Regenerate shotplan.py after changing the mechanism')
    if digest(P/'source'/'native-camera.json')!=data['source_camera']:
        raise RuntimeError('Regenerate shotplan.py after changing the camera')
    scene,copies,groups=copy_stage(parent)
    for k in data['labels']:scene.timeline_markers.new(k['caption'],frame=k['scene'])
    keys=Keys(data['labels'])
    records=data['frames']
    fields={'Stage one':('outer','location',1,-1./32.),'Front cell':('cell','location',1,-1./32.),
            'Focus ring':('focus','rotation_euler',1,-radians(1.)),
            'Mode':('dial','rotation_euler',2,radians(1.)),
            'Release':('trigger','location',2,-1./32.),
            'Iris.01':('iris','rotation_euler',1,-radians(1.))}
    for obj,(channel,member,index,scale) in fields.items():
        keys.write(copies[obj],member,[k['state'][channel]*scale for k in records],index,'Mechanism')
    install_camera(scene.camera,keys,records)
    power_light(copies,keys,records)
    install_lights(scene,copies,groups,keys,records)
    scene.frame_set(420)
    scene.view_layers[0].objects.active=copies['Iris.01']
    parent['Other scene']='Photography contains all ten finished camera angles with the retimed P28 mechanism.'
    result=dict(name=scene.name,count=len(scene.objects),first=1,last=655,source_start=1966,
                source_end=2620,cuts=len(keys.hard)+1,channels=keys.channels,keyframes=keys.n,
                camera=scene.camera.name,frames_sha256=digest(path))
    print('Photography',result,flush=True)
    return result


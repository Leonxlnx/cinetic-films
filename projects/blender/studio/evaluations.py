"""Take the actual factory Bevel modifier's twelve relief states and the
factory Cylinder into the editorial renderer. Blender runs offline, in its
own startup process. No file browser, GUI context, preferences or add-ons.
"""
from pathlib import Path
import sys,math,json
import bpy,bmesh,numpy as np
from mathutils import Matrix

P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'studio'))
import camera as ca
assert bpy.app.background and '--factory-startup' in sys.argv
assert bpy.app.version[:2]==(5,2)
cube=bpy.data.objects['Cube']
cube.data.transform(Matrix.Diagonal((*[v/64 for v in ca.BODY],1.)))
bev=cube.modifiers.new(name='Bevel',type='BEVEL')
bev.width=ca.RADIUS/32
bev.limit_method='ANGLE'
bev.harden_normals=True
bev.affect='EDGES'
for po in cube.data.polygons:po.use_smooth=True
norm=cube.modifiers.new(name='Weighted corner normals',type='WEIGHTED_NORMAL')
norm.keep_sharp=True
states={}
def evaluated(obj):
    obj.update_tag()
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    mesh=obj.evaluated_get(deps).data
    mesh.calc_loop_triangles()
    xyz=np.empty((len(mesh.vertices),3),'f4')
    mesh.vertices.foreach_get('co',xyz.ravel())
    normals=np.empty((len(mesh.corner_normals),3),'f4')
    mesh.corner_normals.foreach_get('vector',normals.ravel())
    idx=np.empty((len(mesh.loop_triangles),3),'i4')
    loops=np.empty_like(idx)
    mesh.loop_triangles.foreach_get('vertices',idx.ravel())
    mesh.loop_triangles.foreach_get('loops',loops.ravel())
    states=np.ascontiguousarray(np.hstack((xyz[idx.ravel()]*32.,normals[loops.ravel()])),dtype='f4')
    return states
for count in range(1,13):
    bev.segments=count
    data=evaluated(cube)
    assert np.isfinite(data).all() and len(data)>32
    states[f'relief{count}']=data
    print('Evaluated',count,len(data)//3,'triangles')
# Actual custom-size cylinder, aligned to the front face in the same scene.
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=30.35/32.,depth=4.8/32.,
    end_fill_type='NGON',align='WORLD',location=(8.5/32,-18.05/32,-1.45/32),
    rotation=(math.pi/2,0.,0.))
cyl=bpy.context.active_object
base=evaluated(cyl)
states['cylinder']=base
# Cyclic ordering and exact polar coordinates anchor the continuous edit.
points=np.asarray([tuple(v.co*32) for v in cyl.data.vertices])
pts=points[points[:,2]>0,:2]
phase=np.argsort(np.angle(pts[:,0]+1j*pts[:,1]))
states['profile']=np.ascontiguousarray(pts[phase],dtype='f4')
assert len(pts)==32
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_mode(type='FACE')
bpy.ops.mesh.select_all(action='DESELECT')
bm=bmesh.from_edit_mesh(cyl.data)
face=max(bm.faces,key=lambda f:f.calc_center_median().z)
face.select_set(True)
bm.faces.active=face
bmesh.update_edit_mesh(cyl.data)
bpy.ops.mesh.inset(thickness=4.73/32,depth=0.,use_even_offset=True)
bpy.ops.mesh.extrude_region_move(TRANSFORM_OT_translate={'value':(0.,4.91/32,0.)})
bpy.ops.object.mode_set(mode='OBJECT')
states['socket']=evaluated(cyl)
print('Cylinder figures',len(base)//3,len(states['socket'])//3)
np.savez_compressed(P/'source'/'bevel-evaluated.npz',**states)
light=bpy.data.lights['Light']
fields={'temperature':light.temperature,'temperatureActive':light.use_temperature,
        'color':list(light.color),'normalize':light.normalize,'exposure':light.exposure}
fields['build']=bpy.app.build_hash.decode()
(P/'refs'/'lamp-values.json').write_text(json.dumps(fields,indent=2))
print('Lamp defaults',fields)


"""Reopen the candidate from disk with no profile, UI session or autoexec.

Verify the camera projections, actual constrained blades and the rig in both
scenes. This process has no access to the build namespace or its variables.
No write to the source file occurs, including after the optional previews.
"""
from pathlib import Path
import math,sys,os,json,argparse,hashlib,time
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parents[1]
if not bpy.app.background or not all(k in sys.argv for k in ('--factory-startup','--disable-autoexec','--offline-mode')):
    raise RuntimeError('Use the isolated factory launcher')
if bpy.app.version[:2]!=(5,2):raise ValueError(bpy.app.version_string)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def require(value,target,field):
    if value!=target:raise ValueError((field,value,target))

a=argparse.ArgumentParser()
a.add_argument('source')
a.add_argument('name')
a.add_argument('--shots',nargs='*',type=int,default=[])
a.add_argument('--width',type=int,default=768)
a.add_argument('--samples',type=int,default=9)
a.add_argument('--source-plan',default='source/photography.json')
ns=a.parse_args(sys.argv[sys.argv.index('--')+1:])
src=(P/ns.source).resolve()
out=(P/'proofs'/ns.name).resolve()
plan=(P/ns.source_plan).resolve()
if not src.is_relative_to(P) or src.suffix!='.blend':raise ValueError(src)
if not out.is_relative_to(P/'proofs') or out==P/'proofs':raise ValueError(out)
if not plan.is_relative_to(P/'source') or plan.suffix!='.json':raise ValueError(plan)
if ns.width%32 or not 320<=ns.width<=1920 or not 1<=ns.samples<=32:raise ValueError('Preview size')
out.mkdir(exist_ok=True,parents=True)

def addons():
    bundled=Path(bpy.app.binary_path).resolve().parent
    listing=sorted(bpy.context.preferences.addons.keys())
    for name in listing:
        code=getattr(sys.modules.get(name),'__file__',None)
        if code and not Path(code).resolve().is_relative_to(bundled):
            raise RuntimeError('Nonfactory add-on in the clean verification environment')
    return listing

report=dict(version=bpy.app.version_string,build=bpy.app.build_hash.decode(),
            file=str(src.relative_to(P)),sha256=sha(src),bytes=src.stat().st_size,
            background=bpy.app.background,factory=True,scripts_disabled=True,offline=True,
            addons=addons(),screens=[],scenes=[],stills=[])
begin=time.perf_counter()
result=bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=True,use_scripts=False)
if 'FINISHED' not in result:raise RuntimeError(result)
require(addons(),report['addons'],'bundled add-ons')
require(len(bpy.data.texts),0,'script text blocks')
require(len(bpy.data.libraries),0,'linked files')
require(len(bpy.data.sounds),0,'sound files')
require(len(bpy.data.movieclips),0,'movie clips')
require(len(bpy.data.scenes),2,'scenes')
require(bool(bpy.app.autoexec_fail),False,'blocked scripts')
require(bpy.context.scene.name,'Aperture','default scene')
report['default_scene']=bpy.context.scene.name
report['scenes_found']=sorted(bpy.data.scenes.keys())
report['resources']={'texts':0,'libraries':0,'sounds':0,'movieclips':0,'drivers':0}
report['plan_sha256']=sha(plan)
data=json.loads(plan.read_text(encoding='utf-8-sig'))
motion=json.loads((P/'source'/'native-motion.json').read_text(encoding='utf-8-sig'))
require(data['source_motion'],sha(P/'source'/'native-motion.json'),'mechanism source')
require(data['source_camera'],sha(P/'source'/'native-camera.json'),'camera source')

for ws in bpy.data.screens:
    for area in ws.areas:
        if area.type=='VIEW_3D' and ws.name=='Layout':
            space=area.spaces.active
            report['screens'].append(dict(name=ws.name,camera=space.region_3d.view_perspective,
                shading=space.shading.type,material=space.shading.color_type,
                overlay=space.overlay.show_overlays))
if not any(k['camera']=='CAMERA' for k in report['screens']):
    raise ValueError('Default scene should open directly on the camera')
for collection in ('objects','meshes','cameras','lights','materials','node_groups','scenes','worlds'):
    for owner in getattr(bpy.data,collection):
        for item in (owner,getattr(owner,'node_tree',None)):
            if item is None:continue
            if item.library:raise ValueError('External library data')
            if getattr(item,'library_weak_reference',None):raise ValueError('Stored asset source')
            ad=getattr(item,'animation_data',None)
            if ad and len(ad.drivers):raise ValueError('Drivers in project')
            nt=getattr(item,'nodes',None)
            if nt is not None and any(n.type=='SCRIPT' for n in nt):raise ValueError('Script node')
packed=[]
for im in bpy.data.images:
    if im.source in ('VIEWER','GENERATED'):continue
    if not im.packed_file:raise ValueError(('Missing packed image',im.name))
    path=im.filepath_raw
    if not path.startswith('//'):raise ValueError('Image path should be relative')
    size=tuple(im.size)
    if min(size)<256:raise ValueError(('Image size',im.name,size))
    digest=hashlib.sha256(im.packed_file.data).hexdigest()
    require(digest,sha(P/'source'/'markings.png'),'packed markings bytes')
    packed.append(dict(name=im.name,path=path,size=size,sha256=digest))
require(len(packed),1,'number of packed images')
report['resources']['images']=packed
paths=[]
if hasattr(bpy.utils,'blend_paths'):
    paths=list(bpy.utils.blend_paths(absolute=False,packed=False,local=True))
    paths=[k for k in paths if k]
    # The render destinations are intentionally simple relative prefixes.
    if any(not p.startswith('//frames/') for p in paths):
        raise ValueError('Non-render external path')
report['resources']['unpacked']=paths
artist=bpy.data.scenes['Aperture']
photo=bpy.data.scenes['Photography']
same=0
for ob in artist.objects:
    if ob.type=='MESH':
        require(photo.objects['Shot • '+ob.name].data,ob.data,'shared mesh')
        same+=1
report['shared_meshes']=same

def scene_check(sc,linked):
    first=1
    count=655 if linked else 96
    prefix='Shot • ' if linked else ''
    def obj(name):return sc.objects[prefix+name]
    require(sc.frame_start,1,'in point')
    require(sc.frame_end,count,'out point')
    require(sc.render.fps,60,'fps')
    require(sc.render.fps_base,1.,'time base')
    require([sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage],[1920,1080,100],'resolution')
    require(sc.render.engine,'CYCLES','reference renderer')
    if not bpy.context.window:raise ValueError('A factory window context is required')
    bpy.context.window.scene=sc
    require(bpy.context.scene,sc,'active background scene')
    at_open=sc.frame_current
    controls=[obj(f'Iris.{i+1:02d}') for i in range(9)]
    for leaf in controls[1:]:
        require(len(leaf.constraints),1,leaf.name)
        c=leaf.constraints[0]
        require(c.type,'COPY_ROTATION',leaf.name)
        require(c.target,controls[0],leaf.name)
        require(c.target_space,'LOCAL',leaf.name)
        require(c.owner_space,'LOCAL',leaf.name)
        require((c.use_x,c.use_y,c.use_z),(False,True,False),leaf.name)
    reference=obj('Rib')
    modifier=reference.modifiers['Array']
    require(modifier.type,'NODES','Array')
    require(modifier.properties.inputs.Socket_5.value,12,'Count')
    sc.frame_set(first)
    dg=bpy.context.evaluated_depsgraph_get()
    rib=reference.evaluated_get(dg)
    ratio=len(rib.data.vertices)/len(reference.data.vertices)
    require(ratio,12.,'evaluated grip count')
    span=rib.dimensions.x*32
    if abs(span-12.55)>.001:raise ValueError(span)
    bevel=obj('Cube').modifiers['Bevel']
    require(bevel.segments,12,'Segments')
    if abs(bevel.width-.2)>.0001:raise ValueError(bevel.width)
    if linked:
        marker={m.frame:m.name for m in sc.timeline_markers}
        require(marker,{r['scene']:r['caption'] for r in data['labels']},'take marks')
    highest={'pixels':0.,'lens':0.,'fstop':0.,'distance':0.,'iris':0.,'travel':0.,'angles':0.}
    def error(kind,target,measured):
        if not math.isfinite(measured):raise ValueError(kind)
        highest[kind]=max(highest[kind],abs(target-measured))
    t=time.perf_counter()
    for f in range(first,count+1):
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        if linked:
            sample=data['frames'][f-1]
            state=sample['state']
            view=sample['view']
            camera=sc.camera.evaluated_get(dg)
            error('lens',view['lens'],camera.data.lens)
            error('distance',view['focus'],camera.data.dof.focus_distance)
            error('fstop',view['fstop'],camera.data.dof.aperture_fstop)
            for ref in view['checkpoints']:
                x,y,z=world_to_camera_view(sc,camera,Vector(ref['world']))
                error('pixels',ref['pixel'][0],1920.*x)
                error('pixels',ref['pixel'][1],1080.*(1.-y))
        else:
            state={name:channel['samples'][(f-1)*8] for name,channel in motion.items()}
        for name,k in [('Stage one','outer'),('Front cell','cell')]:
            error('travel',state[k],-32.*obj(name).evaluated_get(dg).location.y)
        error('travel',state['trigger'],-32.*obj('Release').evaluated_get(dg).location.z)
        error('angles',state['focus'],-math.degrees(obj('Focus ring').evaluated_get(dg).rotation_euler.y))
        error('angles',state['dial'],math.degrees(obj('Mode').evaluated_get(dg).rotation_euler.z))
        for leaf in controls:
            rotated=leaf.evaluated_get(dg).matrix_local.to_euler().y
            error('iris',state['iris'],-math.degrees(rotated))
        if f%120==0:print(sc.name,f,'frames checked',flush=True)
    for k,x in highest.items():
        limit=.035 if k=='pixels' else .0007
        if x>limit:raise ValueError((sc.name,k,x,limit))
    result=dict(name=sc.name,opening=at_open,frames=count,objects=len(sc.objects),
                marker_count=len(sc.timeline_markers),aperture_checks=count*9,
                camera_points=count*4 if linked else 0,
                max_error=highest,array_count=ratio,array_span_mm=span,seconds=round(time.perf_counter()-t,3))
    print('Verified',result,flush=True)
    return result

report['scenes']=[scene_check(artist,False),scene_check(photo,True)]
for x in ns.shots:
    sc=artist if x==0 else photo
    f=38 if x==0 else x
    if not sc.frame_start<=f<=sc.frame_end:raise ValueError(x)
    bpy.context.window.scene=sc
    sc.frame_set(f)
    sc.render.resolution_x=ns.width
    sc.render.resolution_y=ns.width*9//16
    sc.render.threads_mode='FIXED'
    sc.render.threads=3
    sc.cycles.samples=ns.samples
    sc.cycles.device='CPU'
    sc.cycles.use_denoising=True
    if hasattr(sc.cycles,'denoising_use_gpu'):sc.cycles.denoising_use_gpu=False
    dest=out/(sc.name+f'-{f:04d}.png')
    sc.render.filepath=str(dest)
    before=time.perf_counter()
    result=bpy.ops.render.render(write_still=True,scene=sc.name)
    if 'FINISHED' not in result:raise ValueError(result)
    report['stills'].append(dict(scene=sc.name,frame=f,file=dest.name,width=ns.width,
            samples=ns.samples,sha256=sha(dest),seconds=round(time.perf_counter()-before,3)))
    print('Cycles preview',dest.name,flush=True)
require(report['sha256'],sha(src),'original file unmodified')
report['seconds']=round(time.perf_counter()-begin,3)
(out/'reopen.json').write_text(json.dumps(report,indent=2))
print('All project checks passed in',report['seconds'],'s',flush=True)


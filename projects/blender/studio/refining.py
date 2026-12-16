"""A true progressive Cycles proof from one of the project scenes.

The motion test uses independent, accumulative sample budgets on the same
locked camera pose and seed. Only the last exposure has adaptive denoising.
"""
from pathlib import Path
import hashlib,json,time,argparse,sys
import bpy
P=Path(__file__).resolve().parents[1]
if not bpy.app.background or '--factory-startup' not in sys.argv:
    raise RuntimeError('Use the isolated factory launcher')
q=argparse.ArgumentParser()
q.add_argument('source')
q.add_argument('name')
q.add_argument('--frame',type=int,default=1)
q.add_argument('--width',type=int,default=896)
q.add_argument('--samples',nargs='+',default=(1,3,12),type=int)
args=q.parse_args(sys.argv[sys.argv.index('--')+1:])
src=(P/args.source).resolve()
out=(P/'proofs'/args.name).resolve()
if not src.is_relative_to(P) or src.suffix!='.blend':raise ValueError(src)
if not out.is_relative_to(P/'proofs') or out==P/'proofs':raise ValueError(out)
if args.width%32 or not (128<=args.width<=1920):raise ValueError(args.width)
if args.samples!=sorted(args.samples) and isinstance(args.samples,list):raise ValueError(args.samples)
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene
if sc.name!='Aperture':raise ValueError(sc.name)
sc.frame_set(args.frame)
sc.render.engine='CYCLES'
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.resolution_x=args.width
sc.render.resolution_y=args.width*9//16
sc.render.resolution_percentage=100
sc.render.threads_mode='FIXED'
sc.render.threads=3
sc.render.use_persistent_data=True
sc.cycles.device='CPU'
sc.cycles.use_adaptive_sampling=False
sc.cycles.seed=73
if hasattr(sc.cycles,'denoising_use_gpu'):sc.cycles.denoising_use_gpu=False
meta=dict(version=bpy.app.version_string,build=bpy.app.build_hash.decode(),
          scene=str(src.relative_to(P)),src_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
          size=[sc.render.resolution_x,sc.render.resolution_y],engine=sc.render.engine,
          frame=sc.frame_current,camera=list(sc.camera.location),angles=list(sc.camera.rotation_euler),
          lens=sc.camera.data.lens,color=sc.view_settings.view_transform,images=[])
for i,n in enumerate(args.samples):
    t=time.perf_counter()
    if not 1<=n<=64:raise ValueError(n)
    sc.cycles.use_denoising=(i==len(args.samples)-1)
    sc.cycles.samples=n
    target=out/f'{n:02d}.png'
    sc.render.filepath=str(target)
    result=bpy.ops.render.render(write_still=True)
    if 'FINISHED' not in result:raise RuntimeError(result)
    meta['images'].append(dict(samples=n,file=target.name,denoised=sc.cycles.use_denoising,
        sha256=hashlib.sha256(target.read_bytes()).hexdigest(),seconds=round(time.perf_counter()-t,2)))
    print('Cycles sample',n,'saved in',meta['images'][-1]['seconds'],'s',flush=True)
(out/'source.json').write_text(json.dumps(meta,indent=2))

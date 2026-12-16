"""Two bounded 1080p render jobs, each with three independently verifiable sections.
The --parts option restricts work to named sections of the same absolute timeline.
"""
from master import (ROOT,NAMES,ART,FRAMES_AT,V,output_folder,render_slice,assemble,digest,
                    guard,prove,call,FRAMES,FPS)
from pathlib import Path
from types import SimpleNamespace
import argparse,sys,time,json,hashlib,subprocess
from datetime import datetime,timezone
SECTIONS={'first':NAMES[:3],'second':NAMES[3:]}
TEMPORAL=dict(zip(NAMES,[6,4,4,4,6,4]))
def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')
def sha(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def write_json(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=False),'utf8')
    tmp.replace(path)
def receipt():
    guard.budget(ROOT)
    from art import MAP_REV
    code=list(ART)+['../ink.py','prep.py','alignment.py','source.py']
    assets=[p.relative_to(ROOT).as_posix() for p in (ROOT/'assets').iterdir() if p.suffix.lower() in ('.npy','.svg','.ttf','.jpg','.tif')]
    assets.extend('../assets/'+font+'.ttf' for font in ['Text','Semibold','Strong'])
    baked=['cache/'+n for n in ('ao.npy','cycle2.npz','height.npy','registration.npy','route.npy','roofs.npy','index-kerning--19.npy',
                   f'cartography-{MAP_REV}.png',f'ui-ride-4-{MAP_REV}.png',f'ui-map-4-{MAP_REV}.png')]
    for g in ('cache/bg-*.png','cache/stamps-v1/*.png'):
        baked.extend(p.relative_to(ROOT).as_posix() for p in ROOT.glob(g))
    assembly=['master.py','finish.py','deliver.py','cover.py']
    def hashes(paths):
        return {name:digest(ROOT/name) for name in sorted(set(paths)) if (ROOT/name).exists()}
    source=hashes(code)
    data=hashes(assets)
    derived=hashes(baked)
    package=hashes(assembly)
    if len(source)!=len(set(code)):raise FileNotFoundError(set(code)-set(source))
    return dict(picture_code=source,assets=data,baked=derived,assembly=package)
def verify_frozen(before,after):
    changed=[name for group,entries in before.items() for name,h in entries.items() if after[group].get(name)!=h]
    if changed:raise RuntimeError('Picture source changed while rendering '+str(changed))
def music(track):
    items=['cues.json','score.py']
    for pattern in ('audio/*.mp3','audio/*.wav'):
        items.extend(p.relative_to(ROOT).as_posix() for p in ROOT.glob(pattern))
    return dict(master=digest(track),recordings_and_edit={name:digest(ROOT/name) for name in sorted(items)})
def audit_section(folder,name,width=1920):
    p=folder/(name+'.mp4')
    stamp=json.loads(p.with_suffix('.json').read_text('utf8'))
    native=json.loads((folder/(name+'-proof.json')).read_text('utf8'))
    j=NAMES.index(name)
    if stamp['sha256']!=native['stream_sha256']:raise ValueError((name,'source record'))
    if stamp['start']!=FRAMES_AT[j] or stamp['stop']!=FRAMES_AT[j+1]:raise ValueError((name,'range'))
    if stamp['samples']!=TEMPORAL[name]:raise ValueError((name,'exposure'))
    check=prove(p,FRAMES_AT[j+1]-FRAMES_AT[j],width)
    if check['sha256']!=native['stream_sha256']:raise ValueError((name,'encoded stream'))
    if sha(native['inputs'])!=native['inputs_sha256']:raise ValueError((name,'inputs record'))
    return native
def take(o,folder):
    from fast import Fast
    from render import encode
    start=time.perf_counter()
    before=receipt()
    blocks=SECTIONS[o.job]
    selected=list(blocks) if o.parts is None else list(o.parts)
    if not set(selected).issubset(blocks):raise ValueError(('Parts must belong to this half',blocks))
    pending=[]
    for part in selected:
        record=folder/(part+'-proof.json')
        if o.resume and record.exists():
            previous=audit_section(folder,part)
            if previous['inputs_sha256']==sha(before):
                print('Verified existing chapter',part,flush=True)
                continue
        pending.append(part)
    if not pending:return
    machine=Fast(1920,quality=2,variant=7)
    graphics={k:machine.alps.ctx.info.get(k) for k in ('GL_VENDOR','GL_RENDERER','GL_VERSION')}
    for part in pending:
        t=time.perf_counter()
        o.section=part
        o.samples=TEMPORAL[part]
        timings=[]
        def chapter(first,last,path):
            item=SimpleNamespace(width=1920,fps=60,first=first,last=last,out=path,crf=o.crf,
                 samples=o.samples,shutter=o.shutter,instance=machine,timings=timings)
            encode(item)
        render_slice(o,folder,stream=chapter)
        stamp=json.loads((folder/(part+'.json')).read_text('utf8'))
        active=time.perf_counter()-t
        after=receipt()
        verify_frozen(before,after)
        record=dict(section=part,start=stamp['start'],stop=stamp['stop'],completed=utc(),inputs=after,
                    inputs_sha256=sha(after),stream_sha256=stamp['sha256'],wall_seconds=round(active,3),
                    fps=round(stamp['frames']/active,3),shutter_degrees=o.shutter,graphics=graphics,
                    samples=TEMPORAL[part],crf=o.crf,geometry_msaa=4)
        write_json(folder/(part+'-proof.json'),record)
        write_json(folder/(part+'-times.json'),timings)
        print(part,record['fps'],'fps incl. encoder drain and packet check',
              round(time.perf_counter()-start,1),'s elapsed',flush=True)
        before=after
    if o.poster is not None:
        from cover import camera,type_layer,save,BEAT
        b,cam=camera(0,machine)
        machine.alps.typeDepth=0.
        rgb=machine.alps.frame(cam,b*BEAT)
        save(type_layer(rgb,6),ROOT/o.poster)
        print('Cover SHA-256',digest(ROOT/o.poster),flush=True)
def join(o,folder):
    records={name:audit_section(folder,name) for name in NAMES}
    f=ROOT/o.mix
    if not f.exists():call(sys.executable,'-u',ROOT/'score.py','--out',f)
    sound=music(f)
    assemble(o,folder)
    if sound!=music(f):raise RuntimeError('Audio sources changed during mux')
    source=ROOT/o.out
    name=source.stem
    check=prove(source,FRAMES,1920)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_name,codec_type,start_time,duration,sample_rate,channels,nb_frames','-of','json',str(source)]))['streams']
    if len(meta)!=2:raise ValueError('Unexpected streams')
    if any(abs(float(row['start_time']))>.00001 or abs(float(row['duration'])-FRAMES/FPS)>.0001 for row in meta):
        raise ValueError(('AV duration',meta))
    if (meta[1]['codec_name'],meta[1]['sample_rate'],meta[1]['channels'])!=('aac','48000',2):
        raise ValueError('Unexpected audio format')
    identity={p:ch['inputs_sha256'] for p,ch in records.items()}
    varying=sorted(k for k in records[NAMES[0]]['inputs'] if len(set(sha(i['inputs'][k]) for i in records.values()))>1)
    result=dict(picture_sha256=check['sha256'],time=utc(),audio=sound,video=check,streams=meta,
                input_revisions=identity,groups_changed=varying,chapters=records)
    write_json(V/(name+'-receipt.json'),result)
    print('Release candidate',source,check['sha256'],'varying input groups',varying,flush=True)
def main(o):
    guard.budget(ROOT)
    folder=output_folder(o.key)
    o.width=1920
    o.crf=14
    o.shutter=152.
    o.out=Path(o.out or f'review/strava-{o.key}.mp4')
    if o.job in SECTIONS:take(o,folder)
    if o.job=='join' or (o.job=='second' and o.join):join(o,folder)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('job',choices=['first','second','join'])
    p.add_argument('--key',default='release-a')
    p.add_argument('--mix',default='cache/v3e-mix.wav')
    p.add_argument('--out')
    p.add_argument('--poster')
    p.add_argument('--parts',nargs='+',choices=NAMES)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--join',action='store_true')
    main(p.parse_args())

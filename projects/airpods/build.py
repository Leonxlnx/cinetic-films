"""Resumable production render. Run this through the shared queue.

For a new cut choose a fresh name. The picture chunks are individually playable.
Each invocation commits a complete chunk before giving the queue to another job.
The master is remuxed once. No interim AAC padding or second picture encoding.
"""
from pathlib import Path
import argparse,sys,hashlib,time,json,gc,runpy,zipfile,subprocess
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget,report
gentle()
begin=time.monotonic()
def digest(files):
    hasher=hashlib.sha256()
    for f in files:
        hasher.update(f.name.encode('utf8'))
        hasher.update(f.read_bytes())
    return hasher.hexdigest()
def info(path):
    probe=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,nb_frames,avg_frame_rate,color_space,color_transfer,color_primaries,color_range,sample_aspect_ratio,field_order,pix_fmt,channels,sample_rate,codec_name,duration','-of','json',str(path)],check=True,capture_output=True,text=True)
    return json.loads(probe.stdout)['streams']
def mux(parts,out,song,duration):
    paths='\n'.join("file '"+p.name+"'" for p in parts)
    index=parts[0].parent/'concat.txt'
    index.write_text(paths+'\n','utf8')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2','-f','concat','-safe','0','-i',str(index),'-i',str(song),
                    '-t',str(duration),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(out)],check=True)
def version(files,path):
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for f in files:z.write(f,f.name)
def main(a):
    assert a.name.replace('-','').replace('_','').isalnum()
    assert a.samples in (1,2,4,8) and a.temporal>=1
    assert a.width%32==0
    assert 20<=a.seconds<=1500
    out=ROOT/(a.name+'.mp4')
    stage=ROOT/'parts'/a.name
    stage.mkdir(exist_ok=True,parents=True)
    notes=stage/'state.json'
    state={'next':0,'chunks':[]}
    if notes.exists():state=json.loads(notes.read_text('utf8'))
    origin=state['next']
    if not origin and a.mix:
        print('Scoring',flush=True)
        runpy.run_path(str(ROOT/'mix.py'),run_name='__main__')
        gc.collect()
    song=ROOT/'monitor.wav'
    sources=[ROOT/(f+'.py') for f in ('cut','core','reflection','shutter','contact','presence','phone','typeplate','boulevard','city','light','weave','reservoir','scorestage','scoreglass','split_edges','mix','spectrum','render','build')]
    sources+=sorted([f for f in ROOT.iterdir() if f.suffix in ('.vert','.frag','.glsl')])
    support=[ROOT/f for f in ('prepare.py','bake.py','retrieve.py','register.py','artwork.json','sources.json','cues.json','requirements.txt')]
    reference=ROOT/'presence.npz'
    if not reference.exists():reference=ROOT/'presence-b.npz'
    if not reference.exists():raise RuntimeError('Generate contact volumes with presence.py before building this version')
    from retrieve import existing
    assets=[existing(f) for f in ('airpods.npz','airpods-pro.usdz','music.svg','ios-panel.png')]
    shared=('Book.ttf','Text.ttf','Semibold.ttf','apple-white.svg')
    art=ROOT/'source' if all((ROOT/'source'/n).exists() for n in shared) else ROOT.parent/'assets'
    assets+=[art/f for f in shared]+[reference]
    assets+=[ROOT/f for f in ('levels.npy','bands.npy','visibility.npz','monitor.wav')]
    identity=dict(version=digest(sources),assets=digest(assets),type_renderer=digest([ROOT.parent/'ink.py']),
                  width=a.width,samples=a.samples,temporal=a.temporal,crf=a.crf)
    if origin and identity!=state.get('render'):
        raise RuntimeError('This cut has changed. Choose a new --name for changed picture, sound, or output settings.')
    if not origin:
        version(sources+support,stage/'source.zip')
        state['render']=identity
    from render import LENGTH,FPS,Film,render
    if origin<LENGTH:
        print('Render',origin,LENGTH,report(ROOT),flush=True)
        film=Film(a.width,a.samples)
        part=stage/f'part-{origin:05d}.mp4'
        args=argparse.Namespace(out=str(part),first=origin,stop=LENGTH,crf=a.crf,temporal=a.temporal,
                                stride=1,sound=None,until=begin+a.seconds)
        last=render(film,args)
        result=info(part)[0]
        if int(result['nb_frames'])!=last-origin or result['avg_frame_rate']!='60/1':
            raise RuntimeError(('Inconsistent frame count',origin,last,result))
        state['chunks'].append(dict(file=part.name,first=origin,stop=last,seconds=round(time.monotonic()-begin,3),bytes=part.stat().st_size))
        state['next']=last
        notes.write_text(json.dumps(state,indent=2),'utf8')
        print('Commit',state['chunks'][-1],flush=True)
    if state['next']<LENGTH:
        print('Ready to resume',state['next'],'of',LENGTH,'with same command',flush=True)
        return
    parts=[stage/v['file'] for v in state['chunks']]
    mux(parts,out,song,LENGTH/FPS)
    video,audio=info(out)
    assert int(video['nb_frames'])==LENGTH and video['avg_frame_rate']=='60/1'
    assert all(video.get(k)=='bt709' for k in ('color_space','color_transfer','color_primaries'))
    assert video.get('sample_aspect_ratio')=='1:1' and video.get('color_range')=='tv'
    assert video.get('field_order')=='progressive' and video.get('pix_fmt')=='yuv420p'
    assert audio['channels']==2 and int(audio['sample_rate'])==48000
    state['output']=dict(video=video,audio=audio,size=out.stat().st_size)
    notes.write_text(json.dumps(state,indent=2),'utf8')
    print('Master',out,state['output'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',required=True)
    p.add_argument('--width',type=int,default=640)
    p.add_argument('--samples',type=int,default=2)
    p.add_argument('--temporal',type=int,default=1)
    p.add_argument('--crf',type=int,default=15)
    p.add_argument('--mix',action='store_true')
    p.add_argument('--seconds',type=int,default=1320)
    main(p.parse_args())

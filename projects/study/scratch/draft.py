"""Working comparison. This can be resumed on a later ticket."""
from pathlib import Path
from argparse import ArgumentParser
import sys,time,json,shutil,hashlib,subprocess as sp
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('stem')
    a.add_argument('-w',type=int,default=640)
    a.add_argument('-q',type=int,default=0)
    a.add_argument('-s',type=int,default=0)
    a.add_argument('-f',type=int,default=2688)
    a.add_argument('--cap',type=float,default=232.)
    p=a.parse_args()
    if not p.stem.replace('-','').isalnum():raise ValueError(p.stem)
    start=time.monotonic()
    work=ROOT/'scratch'/p.stem
    sealed=work/'sealed'
    if not work.exists():
        sealed.mkdir(parents=True)
        for src in ROOT.iterdir():
            if src.suffix in ('.vert','.frag','.glsl','.py'):shutil.copyfile(src,sealed/src.name)
        (work/'settings.json').write_text(json.dumps({k:v for k,v in vars(p).items() if k!='cap'}))
    else:
        stored=json.loads((work/'settings.json').read_text())
        if stored!={k:v for k,v in vars(p).items() if k!='cap'}:raise ValueError('Settings differ.')
    sys.path.insert(0,str(sealed))
    from film import Movie,FPS
    from score import complete
    parts=[]
    first=p.s
    for save in sorted(work.glob('part-*.json')):
        entry=json.loads(save.read_text())
        if entry['start']!=first:raise ValueError('Unexpected gap.')
        first=entry['stop'];parts.append(entry)
    if first<p.f:
        temp=work/'pending.mp4'
        if temp.exists():raise FileExistsError(temp)
        stage=Movie(p.w,p.q)
        end=start+p.cap if p.cap else None
        try:stop=stage.film(temp,first,p.f,14,deadline=end)
        finally:stage.close()
        name=f'part-{first:04d}'
        entry={'start':first,'stop':stop,'name':name+'.mp4'}
        temp.rename(work/entry['name'])
        (work/(name+'.json')).write_text(json.dumps(entry))
        parts.append(entry)
        first=stop
    if first<p.f:
        print('Checkpoint',first,flush=True)
        sys.exit(0)
    pcm=work/'mix.wav';cue=work/'cues.json'
    if not pcm.exists() or not cue.exists():
        score=complete((p.f-p.s)/FPS,p.s/FPS)
        score.export(pcm,cue)
    listing='ffconcat version 1.0\n'+''.join(f"file '{item['name']}'\nduration {(item['stop']-item['start'])/FPS:.10f}\n" for item in parts)
    (work/'sequence.txt').write_text(listing)
    out=work.with_suffix('.mp4')
    sp.run(['ffmpeg','-hide_banner','-v','error','-n','-f','concat','-safe','1','-i','sequence.txt','-i','mix.wav',
       '-map','0:v:0','-map','1:a:0','-c:v','copy','-video_track_timescale','60000','-c:a','aac','-b:a','288k',
       '-threads:a','1','-movflags','+faststart',str(out)],cwd=work,check=True)
    print(out,'elapsed',round(time.monotonic()-start,2),'cues',len(json.loads(cue.read_text())),flush=True)
    if p.stem=='theorem-b':
        sp.run([sys.executable,str(ROOT/'scratch'/'public_review.py'),str(out)],check=True)

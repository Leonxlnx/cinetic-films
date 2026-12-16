"""Local-only screening copies. Encode resumable six-second pieces in a bounded queue turn."""
from pathlib import Path
import math, os, re, runpy, subprocess as sp, json, sys, tempfile, hashlib
base=Path(__file__).resolve().parent
os.chdir(base.parent)
sys.path.insert(0,"projects")
import guard
guard.gentle()
api=runpy.run_path(str(base/'compact-web.py'))
from stream_encode import digest, probe, packet_probe, work, root
from identity import packet_data
from mobile2 import inspect
import numpy as np
CHUNK=360
def load(p):return json.loads(p.read_bytes())
def put(p,d):
    tmp=p.with_suffix('.next')
    tmp.write_bytes((json.dumps(d,indent=2,ensure_ascii=False)+'\n').encode())
    tmp.replace(p)
def info(slug,q,profile=''):
    assert not profile or re.fullmatch('p[0-9]+',profile)
    assert re.fullmatch('[a-z]+',slug) and 14<=q<=23
    src,sha=api['inspect_ledger'](slug)
    out=work/'compact'/f'{slug}-{sha[:12]}-q{q:g}{profile}'
    out.mkdir(exist_ok=True,parents=True)
    file=out/src.name
    n=int(probe(src)[0]['nb_frames'])
    return src,sha,out,file,n
def parts(n):return [(a,min(CHUNK,n-a)) for a in range(0,n,CHUNK)]
def clip(src,f,frames):
    return ['-threads','2','-ss',f'{f/60:.9f}','-t',f'{frames/60:.9f}','-i',str(src)]
def ff(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-n','-filter_threads','1',*args],check=True)
def vframes(p):
    data=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_streams','-show_data_hash','SHA256','-show_entries','stream=extradata_hash,time_base:packet=pts,data_hash','-of','json',str(p)]))
    stream=data['streams'][0]
    from fractions import Fraction
    assert all(t*Fraction(stream['time_base'])==Fraction(i,60) for i,t in enumerate(sorted(row["pts"] for row in data['packets'])))
    return stream['extradata_hash'],[row['data_hash'] for row in data['packets']]
def fragment(slug,q,f,part,*,profile='',zones=''):
    assert not zones or (profile and re.fullmatch(r'[0-9]+,[0-9]+,b=[0-9.]+(?:/[0-9]+,[0-9]+,b=[0-9.]+)*',zones))
    extra=':zones='+zones if zones else ''
    src,sha,out,file,n=info(slug,q,profile)
    assert f in dict(parts(n))
    count=dict(parts(n))[f]
    final=out/f'p{f:04d}.json'
    if final.exists():
        r=load(final)
        assert r['source']==sha and r['offset']==f and r['n']==count and r['mode']==part and r.get('zones','')==zones
        return
    guard.budget(out)
    with tempfile.TemporaryDirectory(dir=out) as td:
        tmp=Path(td)
        if part=='piece':
            piece=out/f'p{f:04d}.mp4'
            movie=tmp/piece.name
            ff(*clip(src,f,count),'-map','0:v:0','-an','-sn','-dn','-map_metadata','-1','-map_chapters','-1','-c:v','libx264','-preset','fast','-threads:v','4',
               '-x264-params','keyint=120:min-keyint=24:aq-mode=3:aq-strength=0.9:rc-lookahead=28:deblock=-1,-1'+extra,'-crf',str(q),
               '-maxrate:v','40M','-bufsize:v','62M','-pix_fmt','yuv420p','-profile:v','high','-level:v','4.2','-color_range','tv',
               '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-fps_mode:v','passthrough',
               '-video_track_timescale','60000','-movie_timescale','60000',movie)
            before=vframes(movie)
            assert len(before[1])==count
            take=clip(movie,0,count)
        elif part=='scan':
            movie=file
            assert digest(movie)==load(out/'source.json')['sha']
            take=clip(movie,f,count)
        else:raise ValueError(part)
        log=(tmp/'quality.json').relative_to(root)
        lib=f'[0:v]setpts=PTS-STARTPTS[v];[1:v]setpts=PTS-STARTPTS[ref];[v][ref]libvmaf=n_threads=3:n_subsample=4:log_fmt=json:log_path={log.as_posix()}'
        ff(*take,*clip(src,f,count),'-filter_complex_threads','2','-lavfi',lib,'-an','-f','null','-')
        scores=[[r['frameNum']+f,r['metrics']['vmaf']] for r in load(log)['frames']]
        assert [x[0] for x in scores]==list(range(f,f+count,4)),(scores[:1],scores[-1:],count)
        rec=dict(mode=part,source=sha,offset=f,n=count,sha=digest(movie),bytes=movie.stat().st_size,scores=scores)
        print(slug,f,count,'checked',len(scores),'mean',np.mean([x[1] for x in scores]),rec['bytes'],flush=True)
        if zones:rec.update(zones=zones)
        if part=='piece':movie.replace(piece)
        put(final,rec)
def bind(slug,q,profile=''):
    src,sha,out,file,n=info(slug,q,profile)
    data=[load(out/f'p{f:04d}.json') for f,j in parts(n)]
    assert all((m['offset'],m['n'])==k and m['source']==sha for k,m in zip(parts(n),data))
    assert len({m['mode'] for m in data})==1
    if data[0]['mode']=='piece':
        clips=[out/f'p{m["offset"]:04d}.mp4' for m in data]
        assert all(digest(c)==m['sha'] for c,m in zip(clips,data))
        frames=[vframes(c) for c in clips]
        assert len({e[0] for e in frames})==1
        table=out/'table.ffconcat'
        table.write_bytes(('ffconcat version 1.0\n'+''.join("file '"+p.name+"'\n" for p in clips)).encode())
        with tempfile.TemporaryDirectory(dir=out) as td:
            dst=Path(td)/file.name
            title=inspect(src)['format']['tags']['title'].removesuffix(' | Master').removesuffix(' | Web')+' | Web'
            ff('-f','concat','-safe','1','-auto_convert','0','-i',table,'-i',src,'-map','0:v:0','-map','1:a:0','-map_metadata','1','-map_chapters','-1','-metadata','title='+title,
               '-c','copy','-video_track_timescale','60000','-movie_timescale','48000','-movflags','+faststart',dst)
            assert vframes(dst)==(frames[0][0],[p for _,seq in frames for p in seq])
            assert inspect(dst)['format']['tags']=={**inspect(src)['format']['tags'],'title':title}
            assert not file.exists() or digest(file)==digest(dst)
            dst.replace(file)
        log=dict(source=sha,file=file.name,frame=str(n),sha=digest(file),crf=q,video_bytes=file.stat().st_size)
        if profile:log.update(profile=profile,zones={str(c['offset']):c['zones'] for c in data if c.get('zones')})
        put(out/'source.json',log)
    else:
        log=load(out/'source.json')
        assert log['source']==sha and all(m['sha']==log['sha'] for m in data)
    assert log['sha']==digest(file)
    assert packet_probe(src)==packet_probe(file)
    check=packet_data(file);original=packet_data(src)
    assert check['audio']==original['audio'] and check['video']['frames']==original['video']['frames']
    assert all(not x['dts_outliers'] for x in check.values())
    assert int(probe(file)[0]['nb_frames'])==n
    assert digest(src)==sha
    series=[x for m in data for x in m['scores']]
    assert [t for t,val in series]==list(range(0,n,4))
    xs=np.array([v for t,v in series])
    stats=dict(sample_interval=4,samples=len(series),mean=float(xs.mean()),p01=float(np.percentile(xs,1)),p05=float(np.percentile(xs,5)),minimum=float(xs.min()),check_frames=sorted(series,key=lambda r:r[1])[:9])
    print(slug,log['video_bytes'],stats,flush=True)
    put(out/'ready.json',dict(**log,stats=stats,source_bytes=src.stat().st_size,slug=slug,verified=check))
def run(slug,q):
    src,sha,out,file,n=info(slug,q)
    if (out/'ready.json').exists():
        assert digest(file)==load(out/'ready.json')['sha'];return
    mode=load(out/'p0000.json')['mode'] if (out/'p0000.json').exists() else ('scan' if file.exists() else 'piece')
    def enqueue(mark,*args):
        if 'CINETIC_RESERVE_FROM_UTC' in os.environ:
            import datetime
            latest=datetime.datetime.fromisoformat(os.environ['CINETIC_RESERVE_FROM_UTC'])
            if datetime.datetime.now(datetime.timezone.utc)>=latest:
                print('Reserved the render queue for the current films. Resume this local comparison with the same arguments.',flush=True)
                sys.exit(0)
        sp.run([sys.executable,'projects/queue_run.py',f'web-{slug}-{mark}','--',sys.executable,str(Path(__file__).resolve()),slug,str(q),*args],check=True)
    for f,k in parts(n):
        if not (out/f'p{f:04d}.json').exists():enqueue(f,f'{f}',mode)
    if not (out/'ready.json').is_file():enqueue('join','bind')
def turn(slug,q,f,mode):
    import time
    before=time.monotonic()
    fragment(slug,q,f,mode)
    if os.getenv('CINETIC_JOB_CAPPED')!='yes' or mode!='piece':
        return
    # Keep the same per-piece checks. A turn gets at most one film or two minutes plus its current piece.
    src,sha,out,file,n=info(slug,q)
    for i in range(f+CHUNK,n,CHUNK):
        if time.monotonic()-before>120:return
        if not (out/f'p{i:04d}.json').exists():
            guard.budget(out)
            fragment(slug,q,i,mode)
    if all((out/f'p{i:04d}.json').is_file() for i,k in parts(n)):bind(slug,q)
def join_if_needed(slug,q):
    # Also support a parent launched before the resumable in-turn join was added.
    src,sha,out,file,n=info(slug,q)
    if (out/'ready.json').is_file():
        record=load(out/'ready.json')
        assert record['source']==sha and digest(file)==record['sha']
        return
    bind(slug,q)

if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='batch':
        for s in a[1:]:
            slug,q=s.split('=')
            run(slug,float(q))
    elif a[2]=='bind':join_if_needed(a[0],float(a[1]))
    else:turn(a[0],float(a[1]),int(a[2]),a[3])

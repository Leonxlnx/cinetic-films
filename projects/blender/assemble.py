"""Assemble native H.264 runs with no re-encoding or inferred timebases.

Each run starts with an independent IDR and contains 1,000 ticks per frame
on a 60,000 Hz video clock. The final stream has to reproduce the ordered
packet hashes from every run for acceptance.
"""
from pathlib import Path
import math,sys,os,time,json,argparse,subprocess,re,hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
from render import info,entry,signature,utc

RULES=dict(codec_name='h264',profile='High',pix_fmt='yuv420p',field_order='progressive',
           sample_aspect_ratio='1:1',avg_frame_rate='60/1',r_frame_rate='60/1',
           time_base='1/60000',color_space='bt709',color_primaries='bt709',
           color_transfer='bt709',color_range='tv')

def require(actual,expected,key):
    if actual!=expected:raise ValueError((key,actual,expected))

def video_records(path):
    command=['ffprobe','-hide_banner','-v','error','-select_streams','v:0',
             '-show_data_hash','SHA256','-show_entries',
             'stream=extradata_hash,start_pts:packet=pts,dts,duration,flags,size,data_hash',
             '-of','json',str(path)]
    records=json.loads(subprocess.check_output(command))
    return records['streams'][0],records['packets']

def inspect(path,a,b,width=1920):
    vi=info(path)
    for k,target in RULES.items():require(vi[k],target,k)
    require(vi['width'],width,path)
    require(vi['height'],width*9//16,path)
    require(int(vi['nb_frames']),b-a,path)
    if abs(float(vi['duration'])-(b-a)/60.)>1.e-5:raise ValueError(vi)
    stream,packets=video_records(path)
    require(int(stream['start_pts']),0,'first frame')
    require(len(packets),b-a,'packets')
    if 'K' not in packets[0]['flags']:raise ValueError(f'No opening key frame in {path}')
    for i,packet in enumerate(packets):
        require(int(packet['duration']),1000,'packet duration')
        expected=int(packets[0]['dts'])+1000*i
        require(int(packet['dts']),expected,f'decode order {a+i}')
        if not packet.get('data_hash','').startswith('SHA256:'):raise ValueError(packet)
    pts=sorted(int(row['pts']) for row in packets)
    require(pts,list(range(0,(b-a)*1000,1000)),'presentation timestamps')
    vp=dict(first_tick=pts[0],last_tick=pts[-1],time_base=vi['time_base'],
            duration=vi['duration'],num_frames=b-a,extradata=stream['extradata_hash'],
            first_dts=packets[0]['dts'],last_dts=packets[-1]['dts'],
            keyframes=sorted(a+int(v['pts'])//1000 for v in packets if 'K' in v['flags']))
    return vp,[p['data_hash'] for p in packets]

def hash_table(rows):return hashlib.sha256('\n'.join(rows).encode()).hexdigest()

def select(target,end):
    runs=[]
    for p in target.glob('????-????.mp4'):
        if not re.fullmatch(r'\d{4}-\d{4}\.mp4',p.name):continue
        a,b=map(int,p.stem.split('-'))
        if a==0 and b==end:continue
        runs.append((a,b,p))
    if not runs:raise FileNotFoundError(target)
    cursor=0
    for a,b,path in sorted(runs):
        if a!=cursor or b<=a:raise ValueError(('Gap, overlap or empty part',cursor,a,b))
        cursor=b
    if cursor!=end:raise ValueError(('Incomplete edit',cursor,end))
    return sorted(runs)

def collect(name,end=2700,width=1920,replace=False):
    guard.budget(P,10)
    path=P/'frames'/entry(name)
    pieces=select(path,end)
    film=path/f'0000-{end:04d}.mp4'
    pending=path/f'0000-{end:04d}.pending.mp4'
    if film.exists() and not replace:raise FileExistsError(film)
    report=dict(started=utc(),reel=name,size=[width,width*9//16],frames=end,runs=[])
    manifest=['ffconcat version 1.0']
    identities=[]
    for a,b,movie in pieces:
        metadata=json.loads(movie.with_suffix('.json').read_text(encoding='utf-8-sig'))
        require(metadata['start'],a,movie)
        require(metadata['end'],b,movie)
        require(metadata['sha256'],signature(movie),movie)
        vp,ids=inspect(movie,a,b,width)
        if report['runs']:
            first=report['runs'][0]
            require(first['timing']['first_dts'],vp['first_dts'],'initial DTS')
            require(first['timing']['extradata'],vp['extradata'],'H.264 parameters')
        report['runs'].append(dict(file=movie.name,timing=vp,sha256=metadata['sha256'],
                                  packets_digest=hash_table(ids),source_receipt=movie.with_suffix('.json').name,
                                  quality=metadata['quality'],crf=metadata['crf'],engine=metadata['gpu']))
        identities.extend(ids)
        manifest.extend([f'file {movie.name}',f'duration {(b-a)/60.:.10f}'])
        print(movie.name,len(ids),'packets',vp['first_dts'],vp['last_tick'],flush=True)
    order=path/'sequence.ffconcat'
    order.write_text('\n'.join(manifest)+'\n',encoding='utf-8')
    args=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-y',
          '-f','concat','-safe','1','-auto_convert','0','-i',str(order),
          '-map','0:v:0','-map_metadata','-1','-c:v','copy','-video_track_timescale','60000',
          '-movie_timescale','60000','-movflags','+faststart',str(pending)]
    subprocess.run(args,cwd=path,check=True)
    vp,joined=inspect(pending,0,end,width)
    for i,(before,after) in enumerate(zip(identities,joined)):
        require(before,after,f'packet {i}')
    require(len(identities),len(joined),'joined packet count')
    report.update(timing=vp,packet_checks=len(joined),packets_digest=hash_table(joined),
                  command=args,sha256=signature(pending),bytes=pending.stat().st_size,ended=utc())
    os.replace(pending,film)
    film.with_suffix('.json').write_text(json.dumps(report,indent=2))
    print(film.name,len(joined),'identical packets,',report['bytes'],'bytes',report['sha256'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--end',type=int,default=2700)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--replace',action='store_true')
    collect(**vars(p.parse_args()))

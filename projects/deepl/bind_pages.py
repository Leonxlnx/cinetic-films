"""Bind two reprinted GOPs into the archive, with no picture generation loss.

The old 45 s movie has closed keyframes at 753, 873 and 993. Re-expose
753:993 from the complete B source. Copy every other video packet and
the entire original AAC stream unchanged. Check every timestamp and packet,
each decoded full-size picture and random access before the ordinary audit.
"""
from build import *
import verify,page_checks,score_contacts

A=ROOT/'earlier'/'final.mp4'
OUT=WORK/'binding'
FIRST,MID,STOP=753,873,993
PAGE=Pass('page',1920,FIRST,STOP,10,'medium')
MASTER=PASSES['final']

def stored(path):return json.loads(Path(path).read_text('utf-8-sig'))
def rel(cmd):return [str(k).replace(str(ROOT),'.') for k in cmd]
def run(cmd,stdout=subprocess.DEVNULL):
 return subprocess.run(list(map(str,cmd)),check=True,stdout=stdout,**HIDDEN).stdout
def small(cmd):return run(cmd,subprocess.PIPE)
def ffparts():
 return ['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-threads','2','-filter_threads','1']
def packets(path,stream='v'):
 q=['ffprobe','-v','error','-show_packets','-show_streams','-select_streams',stream+':0',
    '-show_entries','stream=duration,start_pts,time_base,extradata_hash:packet=pts,dts,duration,size,flags,data_hash',
    '-show_data_hash','SHA256','-of','json',path]
 a=json.loads(small(q))
 return a['streams'][0],a['packets']
def unique_frame(p):
 indexed={int(v['pts'])//1000:v for v in p}
 assert len(indexed)==len(p)
 return indexed
def seq_hash(p):
 encoded=json.dumps(p,separators=(',',':'),sort_keys=True).encode()
 return hashlib.sha256(encoded).hexdigest()

def command():
 # Same native compression, clock and conversion as a full master. Keep
 # the second keyframe at the existing source frame 873.
 argv=export_arguments(PAGE)
 prefix=argv[:argv.index('pipe:0')+1]
 video=argv[argv.index('-vf'):argv.index('-af')]
 video[video.index('-sc_threshold')+1]='0'
 tail=argv[argv.index('-metadata'):]
 return (prefix+['-map','0:v:0','-an','-map_metadata','-1']+video+
       ['-force_key_frames:v',f'{(MID-FIRST)/FPS:.9f}','-forced-idr','1']+tail)

def mm(p):
 # The input is closed-GOP avc1 already. Auto-conversion to Annex B would
 # add parameter sets at ordinary IDR frames and change their payloads.
 options='video_track_timescale=60000:movie_timescale=60000:movflags=+write_colr'
 split=ffparts()+['-i',A,'-map','0:v:0','-an','-c:v','copy','-avoid_negative_ts','disabled',
    '-f','segment','-segment_format','mp4','-reset_timestamps','1',
    '-segment_times',f'{FIRST/FPS:.6f},{STOP/FPS:.6f}',
    '-segment_format_options',options,OUT/'cut-%d.mp4']
 run(split)
 concat=OUT/'page.ffconcat'
 segments=[('cut-0.mp4',FIRST),('../'+PAGE.temporary.name,STOP-FIRST),('cut-2.mp4',DURATION-STOP)]
 concat.write_text('ffconcat version 1.0\n'+''.join(
     f"file '{name}'\nduration {n/FPS:.6f}\n" for name,n in segments),encoding='ascii')
 av=export_arguments(p)
 join=ffparts()+['-f','concat','-safe','0','-auto_convert','0','-i',concat,'-i',A,
    '-map','0:v:0','-map','1:a:0','-map_metadata','1','-c','copy','-avoid_negative_ts','disabled']
 join+=av[av.index('-metadata'):]
 # Prove compatible AVC configuration for every file handed to concat.
 identifiers={}
 for path,count in [(A,DURATION),(OUT/'cut-0.mp4',FIRST),(PAGE.temporary,PAGE.count),(OUT/'cut-2.mp4',DURATION-STOP)]:
  header,rows=packets(path)
  assert len(rows)==count and header['time_base']=='1/60000'
  assert header['start_pts']==0 and 'K' in rows[0]['flags']
  assert rows[0]['pts']==0 and rows[0]['dts']==-2000
  identifiers[str(path.relative_to(ROOT))]=header['extradata_hash']
 assert len(set(identifiers.values()))==1,identifiers
 run(join)
 return dict(segment=rel(split),join=rel(join),headers=identifiers)

def plate_crc(path,seek=None):
 # Decode the entire progressive native picture. Adler-32 is an additional
 # check here. The exact compressed packet digest is checked with SHA-256.
 q=ffparts()+['-xerror','-err_detect','explode']
 if seek is not None:q+=['-ss',f'{seek/FPS:.9f}']
 q+=['-i',path,'-map','0:v:0','-an','-sn']
 if seek is not None:q+=['-frames:v','3']
 q+=['-fps_mode:v','passthrough','-c:v','rawvideo','-pix_fmt','yuv420p',
      '-threads:v','1','-f','framecrc','pipe:1']
 jobs=[]
 for row in small(q).decode().splitlines():
  if not row or row.startswith('#'):continue
  info=[k.strip() for k in row.split(',')]
  assert int(info[4])==W*H*3//2
  jobs.append(info[5])
 return jobs

def evidence(p):
 out=p.temporary
 src,parts=packets(A)
 dst,new=packets(out)
 body,cut=packets(PAGE.temporary)
 assert src==dst,(src,dst)
 assert body['extradata_hash']==src['extradata_hash']
 assert len(parts)==len(new)==DURATION and len(cut)==STOP-FIRST
 left=unique_frame(parts);right=unique_frame(new)
 assert sorted(left)==sorted(right)==list(range(DURATION))
 assert all('K' in right[f]['flags'] for f in (FIRST,MID,STOP))
 outside=[i for i in range(DURATION) if not FIRST<=i<STOP]
 assert all(right[f]==left[f] for f in outside)
 replacement=unique_frame(cut)
 for i in range(PAGE.count):
  shift=dict(replacement[i])
  for k in ('pts','dts'):shift[k]+=1000*FIRST
  assert right[FIRST+i]==shift,FIRST+i
 sound,a=packets(A,'a')
 heard,b=packets(out,'a')
 assert sound==heard and a==b
 print('Packets checked',len(outside),'original video,',PAGE.count,'re-exposed video,',len(a),'original audio.',flush=True)
 guard.budget(ROOT,10)
 src_frames=plate_crc(A)
 dst_frames=plate_crc(out)
 assert len(src_frames)==len(dst_frames)==DURATION
 changed=[i for i in range(DURATION) if src_frames[i]!=dst_frames[i]]
 assert changed and min(changed)>=FIRST and max(changed)<STOP
 assert dst_frames[FIRST:STOP]==plate_crc(PAGE.temporary)
 starts={}
 for at in (FIRST,MID,STOP):
  hit=plate_crc(out,at)
  assert len(hit)==3 and hit==dst_frames[at:at+3],(at,hit,dst_frames[at:at+3])
  starts[at]=hit
 groups=verify.runs(changed)
 print('All decoded frames checked. Differences at',groups[:10],'Random access',list(starts),flush=True)
 return dict(
   first=FIRST,stop=STOP,reprinted=PAGE.count,untouched=len(outside),verified_packets=len(new),
   AVC_configuration=src['extradata_hash'],preserved_video_digest=seq_hash([left[i] for i in outside]),
   page_packet_digest=seq_hash(cut),AAC_configuration=sound['extradata_hash'],
   preserved_audio_packets=len(a),preserved_audio_digest=seq_hash(a),
   presentation_size=[W,H],decoded_frames=len(src_frames),decoded_changes=groups,
   same_decoded_frames=DURATION-len(changed),outside_differences=0,random_access=starts)
def prepare():
 guard.budget(ROOT,10)
 info=page_checks.sources()
 page_checks.preflight()
 score_contacts.refresh()
 # Any accidental changes to the shutter or letter motion of other scenes
 # would break reproducibility even if the released movie uses old packets.
 a=stored(ROOT/'earlier/work/exposure.json')['motion']
 b=motion_table()
 assert len(a)==len(b)==DURATION
 mismatch=[i for i in range(DURATION) if a[i]!=b[i] and not FIRST<=i<STOP]
 assert not mismatch,mismatch[:30]
 info['unchanged_motion_outside']=DURATION-PAGE.count
 return info

def master(reuse=False):
 OUT.mkdir(exist_ok=True,parents=True)
 t0=time_now()
 source=prepare()
 if reuse:
  page=stored(PAGE.record)
  assert digest(PAGE.temporary)==page['sha256']
  assert page['edit']==folio.edit_key() and page['motion']==folio.motion_key()
 else:page=encode(PAGE,video_command=command())
 print('Binding the new pages into the archived picture.',flush=True)
 cmd=mm(MASTER)
 test=evidence(MASTER)
 note=dict(started=t0,archive=source,commands=cmd,packet_comparison=test,
           page=page,staged=digest(MASTER.temporary),finished=time_now())
 log(WORK/'binding.json',note)
 inputs=folio.record()
 p=MASTER
 manifest={'requested':asdict(p),'started':t0,'motion':key(),'edit':inputs['edit'],
    'score':inputs['score'],'tools':inputs['tools'],'sound_sha256':digest(AUDIO),
    'arguments':cmd['join'],'progress':page['progress'],'scratch':p.temporary.name,
    'integration':'Two closed GOPs between 753 and 993. See work/binding.json.',
    'finished':note['finished'],'sha256':note['staged'],'bytes':p.temporary.stat().st_size}
 log(p.record,manifest)
 produce(p,resume_audit=True)
 assert digest(p.path)==note['staged']
 return note

def preview():
 # Derive the new timing proxy from this exact native cut after verification.
 # Copy its full AAC track to the new proxy unchanged.
 p=PASSES['preview']
 start=time_now()
 master=stored(MASTER.record)
 assert master['checks']=='passed' and digest(MASTER.path)==master['sha256']
 assert master['edit']==folio.edit_key() and master['score']==folio.composition_key()
 args=export_arguments(p)
 sizing=(f'scale={p.width}:{p.height}:in_range=tv:out_range=tv:in_color_matrix=bt709:'
  'out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp+lanczos,'
  'format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
 cmd=ffparts()+['-xerror','-i',MASTER.path,'-map','0:v:0','-map','0:a:0','-map_metadata','-1',
    '-vf',sizing]+args[args.index('-fps_mode:v'):]
 print('Deriving the scored preview at',p.width,p.height,flush=True)
 run(cmd)
 record={k:master[k] for k in ('motion','edit','score','tools','sound_sha256')}
 record.update(requested=asdict(p),started=start,arguments=rel(cmd),progress=[],
    derived_from=master['sha256'],scratch=p.temporary.name,finished=time_now(),
    sha256=digest(p.temporary),bytes=p.temporary.stat().st_size)
 log(p.record,record)
 produce(p,resume_audit=True)


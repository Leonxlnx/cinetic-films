"""Repeatable serial native build. Run this launcher from the workspace with the shared Python."""
from pathlib import Path
import argparse,sys,os,json,re,subprocess as sp,hashlib
from datetime import datetime,timezone
src=Path(__file__).resolve().parent
proj=src.parent
root=proj.parents[1]
output=proj/'output'
sys.path.insert(1,str(proj.parent))
import guard
guard.gentle()
sys.dont_write_bytecode=True
SPANS=((0,608),(608,1200),(1200,2700))
VISUALS='common deck hardware rig takes film glass finder quicklook open_air gallery_motion trim cut_tools cut_tracks workspace wheels cut_motion release render'.split()
AUDIO='score audio musicstudy'.split()
ORIGINALS=['too-fly.mp3','1727.wav','1738.wav','2891.wav']
def sha(path):
 with path.open('rb') as f:
  return hashlib.file_digest(f,'sha256').hexdigest()
def clock():
 return datetime.now(timezone.utc).isoformat(timespec='seconds')
def read(path):
 return json.loads(path.read_text(encoding='utf-8'))
def save(path,data):
 tmp=path.with_suffix(path.suffix+'.tmp')
 tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 os.replace(tmp,path)
def visual_map():
 paths=[src/(name+'.py') for name in VISUALS]+sorted(src.glob('*.frag'))+sorted(src.glob('*.vert'))
 paths+=[proj.parent/'assets'/f for f in ('apple.svg','Display.ttf','Text.ttf','Book.ttf')]
 paths+=sorted((proj/'assets').glob('*.png'))+[proj/'private'/'edit-reference.wav']
 return {p.relative_to(root).as_posix():sha(p) for p in paths}
def verify_originals():
 result={}
 for item in ORIGINALS:
  rec=proj/'private'/item
  fingerprint=sha(rec)
  expected=read(rec.with_name(rec.name+'.source.json'))['hash']
  if fingerprint!=expected:raise ValueError(f'Original recording changed on disk: {rec.name}')
  result[item]=fingerprint
 return result
def visual_key(mapping):
 return hashlib.sha256(json.dumps(mapping,sort_keys=True).encode()).hexdigest()
def chain(*programs):
 for program in programs:
  sp.run([sys.executable,str(src/program[0]),*program[1:]],cwd=root,check=True)
def prep():
 verify_originals()
 chain(('check.py','scales','takes','film','audio','notes'))
def partfile(tag,index):
 return output/f'{tag}-part-{index}.json'
def carry(tag,index,token):
 link=partfile(tag,index)
 if link.exists():
  row=read(link)
  file=output/row['file']
  valid=row.get('visual_key')==token and row['start']==SPANS[index-1][0] and row['end']==SPANS[index-1][1]
  valid=valid and row['quality']==3 and row['width']==1920
  if valid and file.is_file() and sha(file)==row['sha256']:
   return row
 return None
def check_stream(st,count):
 values={'codec_name':'h264','width':1920,'height':1080,'avg_frame_rate':'60/1','color_range':'tv',
         'color_space':'bt709','color_transfer':'bt709','color_primaries':'bt709','nb_frames':str(count)}
 for key,value in values.items():
  if st.get(key)!=value:raise ValueError((key,st.get(key),value))
def part(tag,index,update_mix=False):
 guard.budget(proj)
 if update_mix and index==1:
  verify_originals()
  chain(('check.py','audio','matches-preview','notes'))
 state=visual_map()
 token=visual_key(state)
 if carry(tag,index,token):
  print('Existing picture and source hashes validated for part',index,flush=True)
  return
 a,b=SPANS[index-1]
 attempt=0
 while True:
  name=f'{tag}-p{index}-{attempt:02d}'
  mp4=output/(name+'-video.mp4')
  if not mp4.exists():break
  attempt+=1
 from render import run
 run(name,a,b,1920,3,False,False)
 if state!=visual_map():raise RuntimeError('Picture source changed while rendering')
 row=read(mp4.with_suffix('.json'))
 check_stream(row['info']['streams'][0],b-a)
 if sha(mp4)!=row['sha256']:raise RuntimeError('Part digest changed')
 row.update(file=mp4.name,visual_key=token)
 save(partfile(tag,index),row)
 save(output/(tag+'-picture.json'),state)
 if not os.environ.get('AIR_JOIN_REVIEW_ONLY'):
  import quality
  quality.inspect_part(mp4,tag,index,a,b)
def join(tag,deliver=False):
 guard.budget(proj)
 import render,quality
 originals=verify_originals()
 state=visual_map()
 token=visual_key(state)
 rows=[carry(tag,i,token) for i in range(1,len(SPANS)+1)]
 if not all(rows):raise ValueError('Missing or changed parts. Re-run the same tag to rebuild them.')
 for row in rows:check_stream(row['info']['streams'][0],row['end']-row['start'])
 for x,y in zip(rows,rows[1:]):
  if x['end']!=y['start']:raise ValueError('Noncontiguous edit')
 listing=output/(tag+'.ffconcat')
 # Integer picture boundaries matter here. A rounded movie duration of 10.134 s
 # would shift every packet after the first cut by 40 ticks at our time base.
 manifest='ffconcat version 1.0\n'
 for r in rows:
  duration=(r['end']-r['start'])/60
  manifest+="file '"+r['file']+"'\n"+f'duration {duration:.9f}\n'
 listing.write_text(manifest,encoding='ascii')
 take=0
 while True:
  pending=output/f'{tag}-joined-{take:02d}.mp4'
  dest=output/f'{tag}-screen-{take:02d}.mp4'
  if not pending.exists() and not dest.exists():break
  take+=1
 sp.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-f','concat','-safe','1','-i',str(listing),
  '-map','0:v:0','-an','-c:v','copy','-video_track_timescale','60000','-movflags','+faststart',str(pending)],check=True)
 check_stream(render.stats(pending)['streams'][0],2700)
 render.mux(pending,dest)
 print('Joined without a video transcode',dest.name,dest.stat().st_size,flush=True)
 recipe=dict(utc=clock(),file=dest.name,parts=rows,visual_key=token,originals=originals,
    source_wav_sha256=sha(proj/'private'/'mix.wav'),mix_code={n:sha(src/f'{n}.py') for n in AUDIO})
 quality.verify(dest,tag,recipe)
 if deliver:seal(tag)
def seal(tag):
 """Copy an already verified local screening file after editorial approval."""
 from shutil import copyfileobj
 result=proj/'proof'/tag
 report=read(result/'verification.json')
 recipe=report['render']
 filename=recipe['file']
 if not re.fullmatch(re.escape(tag)+r'-screen-[0-9]+\.mp4',filename):raise ValueError(filename)
 dest=output/filename
 if recipe['visual_key']!=visual_key(visual_map()):raise ValueError('Picture source changed since review')
 if recipe['source_wav_sha256']!=sha(proj/'private'/'mix.wav'):raise ValueError('Stereo source changed since review')
 if recipe['mix_code']!={n:sha(src/f'{n}.py') for n in AUDIO}:raise ValueError('Sound program changed since review')
 if recipe['originals']!=verify_originals():raise ValueError('Source recording changed since review')
 items=[(dest,'final.mp4',report['sha256']),
        (result/'poster.jpg','poster.jpg',report['poster_sha256']),
        (result/'matches.json','matches.json',report['matches_sha256']),
        (result/'verification.json','verification.json',sha(result/'verification.json'))]
 for source,name,digest in items:
  if sha(source)!=digest:raise ValueError(f'Post-verification change in {source.name}')
  target=proj/name
  if target.exists() and sha(target)!=digest:
   raise FileExistsError(f'Existing {name} has been preserved. The new verified copy is {source}')
 for source,name,digest in items:
  target=proj/name
  if not target.exists():
   with source.open('rb') as original,target.open('xb') as copy:copyfileobj(original,copy,1024*1024)
  if sha(target)!=digest:raise ValueError(f'Copy verification failed for {target.name}')
 print('Local screening master confirmed',str(proj/'final.mp4'),report['sha256'],flush=True)
def gate(tag,step,deliver,update_mix=False):
 cmd=[sys.executable,str(proj.parent/'queue_run.py'),'air','--',sys.executable,str(src/'master.py'),'--tag',tag,'--worker',step]
 if deliver:cmd+=['--deliver']
 if update_mix:cmd+=['--mix']
 sp.run(cmd,cwd=root,check=True)
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--tag',required=True)
 parser.add_argument('--prepare',action='store_true',help='Regenerate all artwork and sound from recorded and procedural sources first')
 parser.add_argument('--mix',action='store_true',help='Refresh the sound mix and source measurements at the start of picture part one')
 parser.add_argument('--deliver',action='store_true',help='Also copy the verified cut to final.mp4 inside this project, preserving existing files')
 parser.add_argument('--seal',action='store_true',help='Only copy the already verified cut after editorial review')
 parser.add_argument('--steps',nargs='+',choices=['1','2','3','join'],default=['1','2','3','join'])
 parser.add_argument('--worker',choices=['prepare','1','2','3','join'],help=argparse.SUPPRESS)
 a=parser.parse_args()
 if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,62}',a.tag):parser.error('Use a short alphanumeric cut name')
 if a.seal:
  if a.prepare or a.worker or a.mix or a.deliver:parser.error('Use --seal with only --tag')
  return seal(a.tag)
 if a.worker:
  if a.worker=='prepare':return prep()
  if a.worker=='join':return join(a.tag,a.deliver)
  # A director can request a contiguous finish while part two is queued.
  # Both renders and their verification remain in the one active queue job.
  plan=output/f'{a.tag}-finish.json'
  if a.worker=='2' and not os.environ.get('AIR_JOIN_REVIEW_ONLY') and plan.exists() and not (proj/'final.mp4').exists():
   request=read(plan)
   if request['visual_key']!=visual_key(visual_map()) or request['mix']!=sha(proj/'private'/'mix.wav'):
    raise ValueError('Frozen source does not match the finalization request')
   os.environ['AIR_JOIN_REVIEW_ONLY']='1'
   print('Rendering remaining frames and verifying the joined cut in the current ticket',flush=True)
   # Separate processes release the full offscreen context between passes.
   chain(('master.py','--tag',a.tag,'--worker','2'),
         ('master.py','--tag',a.tag,'--worker','3'))
   return join(a.tag,True)
  return part(a.tag,int(a.worker),a.mix)
 if a.prepare:gate(a.tag,'prepare',a.deliver)
 for step in a.steps:gate(a.tag,step,a.deliver,a.mix and not a.prepare)
if __name__=='__main__':main()

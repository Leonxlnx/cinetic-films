"""Independent decoded-sample checks on each exported cut.

Every position is decoded in strict mode. Presentation cadence, audio trim and
seekability are checked separately from the stream summaries. Only selected
small review images are written. There is no frame sequence cache.
"""
import bench as b
from film import Delivery, DELIVERIES, SCALE, UNIT, video_stats, probe, TITLE
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import json,sys,os,math,re,hashlib,struct,subprocess,zlib
import review
import mastering
import lookback
import stability

def atoms(p):
 out=[]
 end=p.stat().st_size
 with p.open('rb') as f:
  while f.tell()<end:
   at=f.tell()
   size,tag=struct.unpack('>I4s',f.read(8))
   if size==1:size=struct.unpack('>Q',f.read(8))[0]
   if size==0:size=end-at
   assert size>=8 and at+size<=end,(at,size,end)
   out.append([tag.decode('latin1'),at,size])
   f.seek(at+size)
 tags=[q[0]for q in out]
 assert tags.index('moov')<tags.index('mdat')
 return out
def run(args):
 p=subprocess.run(list(map(str,args)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=b.CREATION_FLAGS,stdin=subprocess.DEVNULL)
 if p.stderr:print(p.stderr.decode('utf8','replace')[-1000:],flush=True)
 assert p.returncode==0 and not p.stderr
 return p.stdout

def packets(p,kind,with_hash=False):
 extras=['-show_data_hash','sha256']if with_hash else []
 cmd=['ffprobe','-v','error','-select_streams',kind,'-show_packets',*extras,'-show_entries',
      'packet=pts,dts,duration,flags,size,data_hash,side_data_list','-of','json',p]
 return json.loads(run(cmd))['packets']

def avc(d):
 js=probe(d.output)
 info=js['format']
 assert len(js['streams'])==2
 st,ad=js['streams']
 meta=info['tags']
 assert meta['title']==TITLE and 'independent' in meta['comment'].lower()
 assert 'Users' not in str(meta) and '\\' not in str(meta.get('title',''))
 assert float(info['start_time'])==0 and abs(float(info['duration'])-d.count/b.FPS)<.000001
 assert st['codec_type']=='video' and ad['codec_type']=='audio'
 spec=video_stats(d.output,d,d.count)
 assert ad['codec_name']=='aac' and int(ad['sample_rate'])==48000
 assert ad['channels']==2 and ad['channel_layout']=='stereo'
 assert int(ad['start_pts'])==0 and int(ad['duration_ts'])==d.count*b.SPF
 asserted={k:ad[k] for k in ('codec_name','profile','channels','sample_rate','duration_ts','start_pts','bit_rate')}
 evidence,problems=review.color_headers(d.output,st)
 assert not problems,problems
 for k in ('container','first_avc'):
  assert evidence[k]==dict(colour_primaries=1,transfer_characteristics=1,matrix_coefficients=1,video_full_range_flag=0),evidence
 assert spec['level']==42
 if d.name=='native':
  assert meta['comment']==b.path('public.txt').read_text('utf8').strip()
  assert d.output.stat().st_size<85*(1<<20)
 return dict(sha256=b.sha(d.output),bytes=d.output.stat().st_size,seconds=float(info['duration']),
             title=meta['title'],atoms=atoms(d.output),audio=asserted,video=spec,headers=evidence)
def timeline(d):
 p=packets(d.output,'v:0',True)
 assert len(p)==d.count
 assert sorted(q['pts']for q in p)==list(range(0,d.count*UNIT,UNIT))
 assert all(q['duration']==UNIT for q in p)
 assert all(u['dts']+UNIT==v['dts']for u,v in zip(p,p[1:]))
 # Every compressed picture packet in the delivered file must equal its exact
 # counterpart in the checkpoint, including the first after each seek boundary.
 chapter_table=[]
 for ch in d.chapters():
  b.budget()
  v=packets(ch.path,'v:0',True)
  assert len(v)==ch.z-ch.a
  a,z=ch.a-d.first,ch.z-d.first
  assert p[a]['pts']==a*UNIT and 'K' in p[a]['flags'],(ch.a,p[a]['pts'],p[a]['flags'])
  for q,m in zip(p[a:z],v):
   assert m['pts']+a*UNIT==q['pts']
   assert m['dts']+a*UNIT==q['dts']
   assert q['data_hash']==m['data_hash']
  chapter_table.append(dict(first=ch.a,stop=ch.z,start_pts=p[a]['pts'],samples=len(v),
                             bytes=sum(int(q['size'])for q in p[a:z])))
 a=packets(d.output,'a:0')
 assert all(r['pts']+r['duration']==s['pts'] for r,s in zip(a,a[1:]))
 skip=sum(int(g.get('skip_samples',0))for g in a[0].get('side_data_list',[]))
 start=a[0]['pts']+skip
 stop=a[-1]['pts']+a[-1]['duration']
 assert start==0 and stop==d.count*b.SPF,(start,stop)
 return dict(clock=SCALE,video=len(p),dts0=p[0]['dts'],last_pts=max(q['pts']for q in p),
             chapters=chapter_table,audio=len(a),encoder_skip=skip,audio_start=start,audio_count=stop-start,
             end_trim=1024-a[-1]['duration'])
def rgb_swatch(a,x,y,w,h):
 luma=a[:h].astype(np.float32,copy=False)
 data=a.ravel()
 cb=data[w*h:w*h+w*h//4].reshape(h//2,w//2)
 cr=data[w*h+w*h//4:].reshape(h//2,w//2)
 ys,xs=np.mgrid[y-2:y+3,x-2:x+3]
 Y=(luma[ys,xs]-16.)*255/219
 B=(cb[ys//2,xs//2].astype(float)-128)*255/224
 R=(cr[ys//2,xs//2].astype(float)-128)*255/224
 sample=np.stack([Y+1.5748*R,Y-.187324*B-.468124*R,Y+1.8556*B],axis=2)
 return np.clip(sample,0,255).mean(axis=(0,1))
def graphic_bounds(Y):
 v,u=np.nonzero(Y<96)
 return int(u.min()),int(v.min()),int(u.max()+1),int(v.max()+1)
def byteargs(d):
 return ['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-threads','2','-filter_threads','1','-err_detect','explode']
def pictureargs(d):
 return ['-map','0:v:0','-an','-sn','-pix_fmt','yuv420p','-fps_mode:v','passthrough','-f','rawvideo','-']
def seek(d,f):
 data=run([*byteargs(d),'-ss',f'{(f-d.first)/b.FPS:.6f}','-i',d.output,'-frames:v','1',*pictureargs(d)])
 assert len(data)==d.width*d.height*3//2
 return hashlib.sha256(data).hexdigest()
def decode(d):
 cv=b.cv()
 book=lookback.Book(d)
 reversal=stability.Reversals(d,cv)
 proof=b.read(d.prefix+'-delivery.json')
 expected={row['frame']:row for row in proof['colors']}
 points={}
 rawclock=d.width*d.height*3//2
 w,h=d.width,d.height
 poses=[];changes=[];checks=[];seen={}
 quiet=None
 locked_yuv=None
 changed_hold=[]
 still_diff=[];last_frame=None
 logo_bounds=None
 err=b.path(d.prefix+'-decode.log')
 command=[*byteargs(d),'-i',d.output,*pictureargs(d)]
 print(b.utc(),'Start strict decode',d.path,flush=True)
 with err.open('wb')as log:
  proc=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=log,bufsize=2*rawclock,creationflags=b.CREATION_FLAGS)
  try:
   previous=None
   for f in range(d.first,d.last):
    if (f-d.first)%157==0:b.budget()
    buf=proc.stdout.read(rawclock)
    if len(buf)!=rawclock:raise RuntimeError(('Short decode',f,len(buf)))
    if f in d.cuts[:-1]or 1123<=f<=1127 or f in (1893,2509,2592,d.last-1):seen[f]=hashlib.sha256(buf).hexdigest()
    a=np.frombuffer(buf,np.uint8).reshape(h*3//2,w)
    book.accept(f,a)
    Y=a[:h]
    small=cv.resize(Y,(240,135),interpolation=cv.INTER_AREA)
    reversal.observe(f,small)
    mark=zlib.crc32(buf)
    if previous is not None:
     delta=cv.absdiff(small,previous)
     changes.append((f,round(float(np.mean(delta)),5),int(delta.max()),int(last_frame==mark)))
    previous=small
    last_frame=mark
    if f>=2592:
     if quiet is None:
      quiet=Y.copy()
      locked_yuv=buf
      logo_bounds=graphic_bounds(Y)
     elif buf!=locked_yuv:
      changed_hold.append(f)
     box=graphic_bounds(Y)
     dist=max(abs(m-n)for m,n in zip(box,logo_bounds))
     dev=cv.absdiff(Y,quiet)
     still_diff.append((f,dist,round(float(dev.mean()),6),int(dev.max())))
    if f in expected:
     ref=expected[f]
     got=rgb_swatch(a,ref['x'],ref['y'],w,h)
     delta=float(np.max(np.abs(got-np.array(ref['value']))))
     checks.append(dict(**ref,decoded=np.round(got,3).tolist(),error=round(delta,3)))
    if (f+1-d.first)%540==0:print(b.utc(),'decoded',f+1-d.first,flush=True)
   assert not proc.stdout.read(1),'Extra picture after end of cut'
   code=proc.wait(timeout=120)
  except BaseException:
   if proc.poll() is None:proc.kill()
   proc.wait(timeout=60)
   raise
 assert code==0 and err.stat().st_size==0,(code,err.read_text('utf8',errors='replace')[-640:])
 for f,digest in seen.items():
  b.budget()
  got=seek(d,f)
  assert digest==got,('seek',f,digest,got)
 b.write(d.prefix+'-seek.json',seen)
 sheets=book.save()
 sheets['possible_reversals']=reversal.report()
 b.write(d.prefix+'-changes.json',changes)
 b.write(d.prefix+'-hold.json',still_diff)
 b.write(d.prefix+'-swatches.json',checks)
 for r in checks:
  if max(r['spread'])<1.6:assert r['error']<=5.2,r
 repeated=[f for f,mean,top,same in changes if same and f<2592]
 stats=dict(frames=d.count,checks=checks,seek_count=len(seen),repetitions_before_hold=len(repeated),review=sheets,
            top_motion=sorted(changes,key=lambda r:r[1],reverse=True)[:12],
            held_count=len(still_diff),hold_bounds=logo_bounds)
 if logo_bounds:
  x,y,r,z=logo_bounds
  drift=max(q[1]for q in still_diff)
  stats.update(center_error=[.5*(x+r-w),.5*(y+z-h)],max_bound_drift=drift,
               exact_hold_yuv=not changed_hold,positions_changed=len(changed_hold),
               max_pixel_mae=max(q[2]for q in still_diff),max_pixel_change=max(q[3]for q in still_diff))
  assert len(still_diff)==108 and drift<=2 and max(np.abs(stats['center_error']))<=2
 return stats

def ebu(d):
 proc=subprocess.run([*byteargs(d),'-v','info','-i',str(d.output),'-vn','-sn',
        '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,creationflags=b.CREATION_FLAGS)
 report=proc.stderr.decode('utf8','replace').rsplit('Summary:',1)[-1]
 if proc.returncode:raise RuntimeError(report[-650:])
 loud=float(re.findall(r'\bI:\s+(-?[0-9.]+)\s+LUFS',report)[-1])
 peak=float(re.findall(r'\bPeak:\s+(-?[0-9.]+)\s+dBFS',report)[-1])
 lra=float(re.findall(r'LRA:\s+(-?[0-9.]+)\s+LU',report)[-1])
 if d.count==2700:assert -15.0<=loud<=-14.0 and peak<=-1.2,(loud,peak)
 return dict(integrated=loud,peak=peak,range=lra)

def alternates():
 """Verify what a director is comparing in the two scored studies."""
 from film import PROOF
 left,right=[DELIVERIES['test-'+s]for s in ('a','b')]
 assert left.cuts==right.cuts==PROOF
 a,x,y,z=PROOF
 def summary(d):
  return b.read(d.prefix+'-verified.json')
 def action(d):
  series=[v for v in b.read(d.prefix+'-changes.json')if x<=v[0]<y]
  peak=max(series,key=lambda v:v[1])
  return dict(frames=[x,y],mean=round(sum(v[1]for v in series)/len(series),5),
              peak_mean=peak[1],when=peak[0],source_start=round((x-a)/60,4),
              source_stop=round((y-a)/60,4))
 l,r=summary(left),summary(right)
 assert l['decoded']['frames']==r['decoded']['frames']==z-a
 assert l['sha256']!=r['sha256']
 left_sound,right_sound=[packets(d.output,'a:0',True)for d in (left,right)]
 assert left_sound==right_sound
 assert all(q.get('data_hash','').startswith('SHA256:')for q in left_sound)
 def shots(d):
  return sorted(packets(d.output,'v:0',True),key=lambda q:q['pts'])
 p,q=shots(left),shots(right)
 assert len(p)==len(q)==z-a
 different=[f for f,(i,j)in enumerate(zip(p,q),a)if i['data_hash']!=j['data_hash']]
 assert different and min(different)>=x and max(different)<y
 pairings=dict(begin=a,stop=z,common_samples=(x-a)+(z-y),affected_chapter=[x,y],
               audio_packets_equal=len(left_sound),different_picture_packets=different,
               travel=action(left),direct=action(right))
 b.write('tests/proof-pair.json',pairings)
 print('Matched study packets',pairings['audio_packets_equal'],'audio and',
       pairings['common_samples'],'common pictures',flush=True)
 return pairings

def finish(name,mode='full'):
 d=DELIVERIES[name]
 b.budget()
 meta=avc(d)
 meta['clock']=timeline(d)
 meta['loudness']=ebu(d)
 print('Delivery',name,'frames',meta['clock']['video'],'audio samples',meta['clock']['audio_count'],
       'Loudness',meta['loudness'],flush=True)
 b.write(d.prefix+'-verified.json',meta)
 if mode=='tags':return meta
 meta['decoded']=decode(d)
 print('Seek checks',meta['decoded']['seek_count'],'locked frames',meta['decoded']['held_count'],flush=True)
 if d.count==2700:
  meta['sound']=mastering.verify_audio(d.output,public=d.name=='native')
  assert meta['sound']['true_peak']<=-1.2
  assert -15<=meta['sound']['loudness']<=-14
 b.write(d.prefix+'-verified.json',meta)
 print(b.utc(),name,'verified',meta['sha256'],flush=True)
 return meta

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 if len(sys.argv)<2:raise SystemExit('Specify proof, preview or native')
 jobs=('test-a','test-b')if sys.argv[1]=='proof' else (sys.argv[1],)
 for name in jobs:finish(name,*sys.argv[2:])

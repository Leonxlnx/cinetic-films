"""Windward | local full-stream and frame-level verification. Run through the workstation gate."""
from export import *
from PIL import Image,ImageDraw,ImageFont
import re,collections,shutil
import mix
SCRIPTS=D.parents[1]/'cinetic-studio/scripts'
PROOF=(384,216)
CUTS={22,36,514,686,837,943,1029,1234,1286,1740,1846,2126,2229}
OUTLINE='scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'
POSTER=2008
HERO=[1921,1947,1978,2008,2036,2056,2084,2104]
CONTACTS=[132,153,343,578,650,772,943,1126,1145,1234,1286,1315,1424,1514,1675,1740,1825,1846,1886,2173,2207,2229,2358,2413,2440,2467,2500,2571,2609]
BANDS=[(118,165,4),(321,362,4),(511,557,4),(615,681,4),(701,790,5),(923,966,3),(1100,1172,4),
       (1211,1297,4),(1300,1361,4),(1370,1414,4),(1490,1551,4),(1617,1700,4),(1802,1892,4),
       (2157,2202,3),(2210,2242,3),(2300,2373,4),(2405,2475,4),(2480,2539,5),(2552,2614,3)]
def boxscan(path):
 # Confirm actual atom order and the range byte of the ISO nclx color information.
 size=Path(path).stat().st_size
 atoms=[];moov=None;loc=0
 with Path(path).open('rb') as f:
  while loc<size:
   raw=f.read(8)
   if len(raw)<8:raise ValueError('Short atom header')
   n,name=struct.unpack('>I4s',raw)
   name=name.decode('ascii')
   header=8
   if n==1:n=struct.unpack('>Q',f.read(8))[0];header=16
   if n==0:n=size-loc
   if n<header or n>size-loc:raise ValueError(name)
   atoms.append(name)
   if name=='moov':moov=f.read(n-header)
   loc+=n;f.seek(loc)
 assert moov is not None and atoms.index('moov')<atoms.index('mdat')
 pos=moov.find(b'colrnclx')
 assert pos>=0,'No nclx declaration in the file'
 colors=struct.unpack('>HHHB',moov[pos+8:pos+15])
 assert colors[:3]==(1,1,1) and colors[3]>>7==0,colors
 return dict(atoms=atoms,nclx=list(colors))
def h264_signal(file):
 cmd=ff(['-i',str(file),'-map','0:v:0','-c:v','copy','-frames:v','1','-bsf:v','trace_headers','-f','null','NUL' if os.name=='nt' else '/dev/null'])
 cmd[cmd.index('error')]='info'
 result=run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 text=result.stderr.decode('utf-8','replace')
 meta={}
 for key in ['video_full_range_flag','colour_primaries','transfer_characteristics','matrix_coefficients',
             'frame_mbs_only_flag','num_units_in_tick','time_scale','max_num_ref_frames']:
  a=re.search(r'\b'+key+r'\s+.+?=\s*(\d+)\s*$',text,re.MULTILINE)
  if not a:raise ValueError((key,'missing VUI field'))
  meta[key]=int(a.group(1))
 assert meta['video_full_range_flag']==0 and meta['frame_mbs_only_flag']==1
 assert all(meta[k]==1 for k in ('colour_primaries','transfer_characteristics','matrix_coefficients'))
 assert meta['time_scale']==120*meta['num_units_in_tick']
 return meta
def selected(start,stop):
 fs={start,stop-1,LOCK,LOCK+4,LOCK+26,LOCK+61,0,117,344,399,578,772,943,1065,1126,1132,
     1285,1286,1320,1424,1517,1583,1662,1675,1783,1845,1846,1886,2170,2185,2195,2228,2229,
     2311,2357,2430,2454,2500,2501,2571,2588,2608,*HERO,*REELS}
 details=json.loads((D/'details.json').read_text('utf-8-sig')) if (D/'details.json').exists() else []
 fs.update(q[0] for q in details)
 fs.update(proofs(1920))
 fs.update(j+9 for j in REELS if j+9<LENGTH)
 return sorted(f for f in fs if start<=f<stop)
def contact(path,files,start=0,size=PROOF,n=4,quality=94):
 if not files:return
 width,height=size
 row=21
 out=Image.new('RGB',(width*n,(height+row)*math.ceil(len(files)/n)),'#123041')
 ink=ImageDraw.Draw(out)
 font=ImageFont.truetype(str(D/'src/Figtree.ttf'),16)
 for i,(index,src) in enumerate(files):
  x=i%n*width;y=i//n*(height+row)
  if isinstance(src,np.ndarray):cell=Image.fromarray(src)
  else:cell=Image.open(src).convert('RGB')
  if cell.size!=size:cell=cell.resize(size,Image.Resampling.LANCZOS)
  out.paste(cell,(x,y))
  stamp=f'f{index:04d}     {index/60:.3f} s'
  ink.text((x+10,y+height+1),stamp,font=font,fill='#ffefd6')
 out.save(path,quality=quality,subsampling=0)
def picture_path(output,f):
 return output/f'f{f:04d}.png'
def read_octets(stream,n):
 buf=bytearray(n);view=memoryview(buf)
 start=0
 while start!=n:
  cnt=stream.readinto(view[start:])
  if not cnt:
   if not start:return None
   raise RuntimeError(f'Incomplete RGB output ({start}/{n})')
  start+=cnt
 return buf
def streaks(values):
 intervals=[];first=None;prev=None
 for q in sorted(values):
  if prev is None or q!=prev+1:
   if first is not None:intervals.append([first,prev])
   first=q
  prev=q
 if first is not None:intervals.append([first,prev])
 return intervals
def strict(movie,start,stop,output):
 fs=selected(start,stop)
 expr='+'.join(f'eq(n,{x-start})' for x in fs)
 width,height=PROOF
 thumb=f'scale={width}:{height}:flags=area+accurate_rnd:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'
 filters=f"[0:v:0]split=2[a][b];[a]{thumb}[thumb];[b]select='{expr}',{OUTLINE}[full]"
 cmd=ff(['-err_detect','explode','-i',str(movie),'-filter_complex_threads','1','-filter_complex',filters,
        '-map','[full]','-fps_mode','passthrough','-threads','1','-c:v','png','-compression_level','2',
        '-start_number','0',str(output/'still-%03d.png'),'-map','[thumb]','-fps_mode','passthrough',
        '-threads','1','-pix_fmt','rgb24','-c:v','rawvideo','-f','rawvideo','pipe:1'])
 dec=output/'decode.log'
 watches=set(range(start,stop,30))|{start,stop-1,LOCK}|set(fs)
 accents=set()
 for cut in CUTS|set(CONTACTS)|set(REELS):
  accents.update([cut-2,cut-1,cut,cut+1,cut+2])
 watches.update(accents)
 for lo,hi,dx in BANDS:watches.update(range(lo,hi+1,dx))
 history=[]
 pictures={}
 previous=None;decoded=0
 with dec.open('wb') as log:
  proc=subprocess.Popen(cmd,cwd=str(D),stdin=subprocess.DEVNULL,stderr=log,stdout=subprocess.PIPE,bufsize=2**20)
  try:
   while True:
    packet=read_octets(proc.stdout,width*height*3)
    if packet is None:break
    image=np.frombuffer(packet,dtype=np.uint8).reshape((height,width,3))
    f=start+decoded;decoded+=1
    if decoded%300==0:
     guard.budget(D,10)
     print(f'[{hhmm()}] Decoded {decoded} positions to f{f}.',flush=True)
    if f in watches:pictures[f]=image.copy()
    if previous is not None:
     delta=cv.absdiff(previous,image)
     grey=cv.cvtColor(delta,cv.COLOR_RGB2GRAY)
     history.append([f,float(grey.mean()),float(np.mean(grey>=20)),int(delta.max())])
    previous=image
   code=proc.wait(timeout=45)
   if code:
    log.flush()
    raise RuntimeError(dec.read_text('utf-8','replace')[-1800:])
  except BaseException:
   if proc.poll() is None:proc.kill();proc.wait()
   raise
 assert dec.stat().st_size==0,dec.read_text('utf-8',errors='replace')[-750:]
 assert decoded==stop-start,(decoded,stop-start)
 for i,f in enumerate(fs):
  native=output/f'still-{i:03d}.png'
  fresh=picture_path(output,f)
  assert native.is_file()
  os.replace(native,fresh)
 def board(name,indices,n=4,chunk=24):
  items=[(f,pictures[f]) for f in indices if f in pictures]
  for j in range(0,len(items),chunk):
   contact(output/f'{name}-{j//chunk+1:02d}.jpg',items[j:j+chunk],n=n)
 board('overview',sorted(set(range(start,stop,30))|{start,stop-1}),n=5,chunk=30)
 keys=[k for k in sorted(CUTS|set(REELS)) if start<k<stop]
 board('joins',[k+e for k in keys for e in (-2,-1,0,1,2)],n=5,chunk=25)
 board('action',[k+e for k in CONTACTS if start<k<stop for e in (-2,-1,0,1,2)],n=5,chunk=25)
 for lo,hi,dx in BANDS:board(str(lo),range(lo,hi+1,dx),n=4,chunk=28)
 np.savetxt(output/'changes.csv',np.asarray(history),delimiter=',',header='frame,mean_absolute,area_over_20,max_change',fmt=['%d','%.5f','%.6f','%d'],comments='')
 repeats=streaks(f for f,m,r,d in history if d==0 and f<LOCK)
 short=streaks(f for f,m,r,d in history if m<.012 and f<LOCK)
 spikes=sorted([row for row in history if row[0] not in CUTS],key=lambda q:q[1],reverse=True)[:14]
 tail=[(m,r,d) for f,m,r,d in history if f>LOCK]
 transition=[]
 for row in history:
  f,m,r,d=row
  if f in CUTS or f in REELS:transition.append([f,round(m,3),round(r,5),d])
 return dict(decoded=decoded,exact_thumbnail_repeats_before_lock=repeats,low_motion=short,
             largest_changes_without_cuts=spikes,adjacent_at_boundaries=transition,
             max_mean_change_on_hold=max([m for m,r,d in tail]+[0.]))
def check_seek(source,folder,frames,start):
 # Moving forward from each independent IDR must arrive on the same pixels as a full decode.
 tested=[]
 for f in frames:
  t=max(0,(f-start)/FPS-.000003)
  cmd=ff(['-ss',f'{t:.7f}','-i',str(source),'-map','0:v:0','-frames:v','1','-an','-vf',OUTLINE,
          '-threads','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
  raw=run(cmd,stdout=subprocess.PIPE).stdout
  expected=Image.open(picture_path(folder,f)).convert('RGB')
  assert raw==expected.tobytes(),('Inexact chapter seek',f,len(raw))
  tested.append(f)
 return tested
def signature(folder,width):
 def point(f):
  image=np.asarray(Image.open(picture_path(folder,f)).convert('RGB'),dtype=np.int16)
  grain=np.max(np.abs(image-image[8,8]),axis=-1)
  y,x=np.nonzero(grain>69)
  cx=(x.min()+x.max()+1)*.5
  cy=(y.min()+y.max()+1)*.5
  return image,[float(cx),float(cy)],list(map(int,[x.min(),y.min(),x.max()+1,y.max()+1]))
 own,mid,box=point(LOCK)
 targets=[LOCK+4,LOCK+26,LOCK+61,LENGTH-1]
 checks=[]
 for f in targets:
  test,offset,bounds=point(f)
  delta=np.abs(own-test)
  checks.append(dict(frame=f,center=offset,mean_delta=float(delta.mean()),offset_gt_10=float(np.mean(delta>10))))
  assert abs(offset[0]-width*.5)<=1.5 and abs(offset[1]-width*9/32)<=1.5,(f,offset)
 return dict(locked=LOCK,positions=LENGTH-LOCK,seconds=(LENGTH-LOCK)/FPS,center=mid,pixels=box,stability=checks)
def codec_check(mode,folder):
 """Compare intentional source texture with the decoded picture in the same patch."""
 width,start,stop=LAUNCH[mode]
 unit=width//5
 height=unit*9//16
 rows=[];missing=[];boards=[]
 def light(a):
  v=a.astype(np.float32)
  return .2126*v[...,0]+.7152*v[...,1]+.0722*v[...,2]
 def structure(x,y):
  blur=lambda a:cv.GaussianBlur(a,(11,11),1.5)
  m=blur(x);n=blur(y)
  contrast=2*(blur(x*y)-m*n)+(255*.03)**2
  var=blur(x*x)+blur(y*y)-m*m-n*n+(255*.03)**2
  return float(np.mean((2*m*n+(255*.01)**2)/(m*m+n*n+(255*.01)**2)*contrast/var))
 for f,(l,t,r,b) in sorted(proofs(width).items()):
  if f<start or f>=stop:continue
  stored=TESTS/mode/f'paint-{f:04d}.png'
  if not stored.is_file():missing.append(f);continue
  original=np.asarray(Image.open(stored).convert('RGB'))
  decoded=np.asarray(Image.open(picture_path(folder,f)).convert('RGB').crop((l,t,r,b)))
  assert original.shape==decoded.shape==(height,unit,3)
  a=light(original);d=light(decoded)
  error=d-a
  rows.append(dict(frame=f,box=[l,t,r,b],ssim=round(structure(a,d),5),
                   y_psnr=round(float(-10*math.log10(max(1.e-9,np.mean(error**2)/65025.))),2),
                   y_shift=round(float(error.mean()),2),y_mae=round(float(np.abs(error).mean()),2)))
  delta=cv.convertScaleAbs(error,alpha=6.)
  difference=cv.cvtColor(delta,cv.COLOR_GRAY2RGB)
  boards.append((f,np.concatenate((original,decoded,difference),axis=1)))
 for j in range(0,len(boards),6):
  contact(folder/f"print-{j//6+1:02d}.jpg",boards[j:j+6],size=(unit*3,height),n=1,quality=97)
 if rows:
  weakest=min(rows,key=lambda a:a['ssim'])
  print('Lowest local luma SSIM',weakest,flush=True)
 return dict(patches=rows,missing_preencode=missing)
def cover(folder,f=POSTER):
 assert picture_path(folder,f).is_file()
 img=Image.open(picture_path(folder,f)).convert('RGB')
 assert img.size==(1920,1080)
 dst=D/'poster.jpg'
 img.save(dst,quality=96,subsampling=0,optimize=True)
 return dict(frame=f,sha256=sha(dst),bytes=dst.stat().st_size)
def edit_review(movie,folder):
 opts=['--web','--fps','60','--seconds','45','--size','1920x1080','--edit',str(D/'edit.json'),
       '--launch','--cues',str(D/'cues.json'),'--html','--out',str(folder/'launch')]
 # Group all fifteen native gesture points into one extra sequential decode.
 for f,x,y in json.loads((D/'details.json').read_text('utf-8-sig')):
  opts.extend(['--detail',str(f),str(x),str(y)])
 args=[sys.executable,str(SCRIPTS/'review.py'),str(movie),*opts]
 with (folder/'launch.log').open('wb') as log:
  ret=subprocess.run(args,cwd=D,env={**os.environ,'PYTHONIOENCODING':'utf-8'},stdout=log,stderr=subprocess.STDOUT)
 return dict(exit=ret.returncode,output='launch.log')
def audio_proof(movie,a):
 meters=mix.meters(movie)
 decoded=mix.decode(movie)
 mono=decoded.mean(axis=1)
 rms=lambda x:float(20*np.log10(1.e-10+np.sqrt(np.mean(x*x))))
 comparison=float(np.corrcoef(decoded[:,0],decoded[:,1])[0,1])
 key=dict(loudness=meters,channels=a['channels'],bitrate=int(a['bit_rate']),sample_rate=int(a['sample_rate']),
          stream_ticks=int(a['duration_ts']),decoded_samples=len(decoded),codec=a['codec_name'],
          mono_rms=round(rms(mono),3),stereo_rms=round(rms(decoded),3),correlation=round(comparison,4),
          tail_rms=round(rms(decoded[-16000:]),3))
 return key
def check_sources(movie,meta):
 t=meta['format']['tags']
 assert t['title']==TITLE
 assert t.get('comment')==public()
 leaks=['/Users/','E:\\','D:\\','C:\\','FileManager','private/reference']
 assert not any(b in str(t) for b in leaks)
 return dict(title=t['title'],embedded_credit_bytes=len(t['comment'].encode('utf-8')))
def audit(mode):
 width,start,stop=LAUNCH[mode]
 folder=R/(mode+'-audit')
 folder.mkdir(exist_ok=True,parents=True)
 file=output_file(mode)
 guard.budget(D,10)
 delivery=R/(mode+'-audit.json')
 info=streams(file)
 v=video_parameters(file,width,width*9//16,stop-start)
 a=info['streams'][1]
 assert len(info['streams'])==2
 assert (a['codec_name'],int(a['sample_rate']),a['channels'],a['start_pts'])==('aac',48000,2,0),a
 assert a['time_base']=='1/48000'
 drift=abs(a['duration_ts']-(stop-start)*800)
 assert (mode=='proof' and drift<60) or drift==0,(mode,drift)
 stats=dict(mode=mode,sha256=sha(file),bytes=file.stat().st_size,atoms=boxscan(file),
            metadata=check_sources(file,info),signal=h264_signal(file),
            video={k:v[k] for k in ['codec_name','profile','level','width','height','time_base','start_pts','duration',
                                    'sample_aspect_ratio','field_order','pix_fmt','avg_frame_rate','color_space',
                                    'color_range','color_primaries','color_transfer','nb_frames','extradata_hash']})
 reels=[f for f in REELS if start<=f<stop]
 stats['packets']=check_packets(file,stop-start,[f-start for f in reels])
 print('Stream metadata and color',stats['metadata'],stats['signal'],flush=True)
 note(delivery,stats)
 stats['strict']=strict(file,start,stop,folder)
 stats['hold']=signature(folder,width)
 stats['printing']=codec_check(mode,folder)
 note(delivery,stats)
 stats['seek']=check_seek(file,folder,sorted(reels+[f+9 for f in reels if f+9<stop]),start)
 stats['audio']=audio_proof(file,a)
 print('Hold',stats['hold'],flush=True)
 print('Audio',stats['audio'],flush=True)
 print('Exact chapter seeks at',stats['seek'],flush=True)
 note(delivery,stats)
 if mode=='final':
  assert file.stat().st_size<85*1024**2,'Check bitrate and texture budget'
  assert -15<=stats['audio']['loudness']['i']<=-14
  assert stats['audio']['loudness']['tp']<=-1.2
  stats['poster']=cover(folder)
  matches=mix.audit_final(file)
  stats['cues']=dict(count=len(matches),matches=len([i for i in matches if i['evidence']=='match']),
                     delayed=[i for i in matches if i.get('delay_ms') is not None and abs(i['delay_ms'])>1.])
  note(delivery,stats)
  stats['web']=edit_review(file,folder)
 note(delivery,stats)
 print('Verified',mode,'summary',delivery.name,flush=True)
 return stats
if __name__=='__main__':audit(sys.argv[1])

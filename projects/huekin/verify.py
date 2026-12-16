"""Inspect the actual joined file, including the independent chapter seeks."""
from build import *
import struct,itertools,re,collections,zlib
from PIL import Image
import numpy as np
from listening import contacts,meters,read_program,meter_points
from picture import FIRST,LOST,FIXED,PAPER,OTHER,chosen_pair,rgb,ratio,u24,web

def strict(path):
 return ['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-err_detect','explode',
  '-threads','2','-filter_threads','1','-i',str(path)]
def seek_args(path,index):
 args=strict(path)
 if index<1:return args
 i=args.index('-i')
 return args[:i]+['-ss',f'{index/60-.0001:.8f}']+args[i:]
def decode_checksums(path,index=0,n=None):
 args=seek_args(path,index)
 if n:args+=['-frames:v',str(n)]
 args+=['-map','0:v:0','-an','-sn','-c:v','rawvideo','-pix_fmt','yuv420p',
        '-threads:v','1','-fps_mode:v','passthrough','-f','framecrc','pipe:1']
 values=[]
 text=subprocess.check_output(args).decode('utf8')
 for ln in text.splitlines():
  if not ln or ln.startswith('#'):continue
  info=[i.strip() for i in ln.split(',')]
  assert int(info[2])==len(values),(info[:6],len(values))
  assert int(info[3])==1
  values.append(info[5])
 return values
def audio_hash(path):
 args=strict(path)+['-map','0:a:0','-vn','-sn','-c:a','copy','-f','hash','-hash','SHA256','pipe:1']
 return subprocess.check_output(args).decode().strip()
def packet_check(path,fmt):
 packets=packet_info(path)
 charts=packet_info(path,'a:0')
 keys=sorted(p['pts']//1000 for p in packets if 'K' in p['flags'])
 sections=[q-fmt.first for q in fmt.cuts[:-1]]
 assert all(q in keys for q in sections),[keys,sections]
 assert packets[0]['pts']==0 and 'K' in packets[0]['flags']
 assert charts[0]['pts'] in (-1024,0)
 assert sum(p['duration'] for p in charts if p['pts']>=0)==fmt.count*FRAME
 assert all(p['dts']+p['duration']==q['dts'] for p,q in zip(charts,charts[1:]))
 h=audio_hash(path)
 if fmt.full:assert h==audio_hash(DIR/'mix.m4a')
 return dict(video=len(packets),audio=len(charts),chapter_starts=sections,keyframes=keys,
  first_audio_packet=charts[0]['pts'],audible_samples=fmt.count*FRAME,packet_audio_hash=h)
def boxes(path):
 # Read actual moov metadata, including container-level colr values.
 parts=[];moov=b''
 size=path.stat().st_size
 with path.open('rb') as fp:
  while fp.tell()<size:
   pos=fp.tell()
   n,tag=struct.unpack('>I4s',fp.read(8))
   tag=tag.decode()
   if n==1:n=struct.unpack('>Q',fp.read(8))[0]
   if n==0:n=size-pos
   assert 8<=n<=size-pos
   if tag=='moov':moov=fp.read(n-8)
   fp.seek(pos+n)
   parts.append(tag)
 assert parts.index('moov')<parts.index('mdat')
 i=moov.index(b'colrnclx')+8
 cp,tr,mx,fl=struct.unpack('>HHHB',moov[i:i+7])
 assert (cp,tr,mx,fl>>7)==(1,1,1,0),(cp,tr,mx,fl)
 assert b'\\Users\\' not in moov and b'workspace' not in moov
 assert TITLE.encode('utf8') in moov
 return dict(order=parts,container='nclx',primaries=cp,transfer=tr,matrix=mx,full=fl>>7)
def codec(path):
 args=['ffmpeg','-hide_banner','-v','info','-nostdin','-threads','1','-i',str(path),
  '-map','0:v:0','-frames:v','2','-an','-c:v','copy','-bsf:v','trace_headers','-f','null','-']
 audit=subprocess.run(args,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,check=True)
 log=audit.stderr.decode('utf8',errors='ignore')
 values={}
 for k,must in [('video_full_range_flag',0),('colour_primaries',1),('transfer_characteristics',1),
  ('matrix_coefficients',1),('frame_mbs_only_flag',1),('chroma_format_idc',1)]:
  items={int(q) for q in re.findall(r'\b'+k+r'\s+[\d.]+\s*=\s*(\d+)',log)}
  if items!={must}:
   lines=[l for l in log.splitlines() if k in l]
   raise ValueError([k,must,items,lines[:2]])
  values[k]=must
 return values
def repeats(seq,start=0):
 i=start;out=[]
 for k,g in itertools.groupby(seq):
  run=sum(1 for _ in g)
  if run>1:out.append([i,i+run-1,run])
  i+=run
 return sorted(out,key=lambda a:-a[2])
def checks(path,fmt):
 nums=decode_checksums(path)
 assert len(nums)==fmt.count,(len(nums),fmt.count)
 spans=repeats(nums,fmt.first)
 f=fmt.first
 seen=[]
 for a,b in fmt.ranges:
  guard.budget(ROOT,10)
  j=a-f
  held=decode_checksums(path,j,3)
  assert held==nums[j:j+3],('seek',a,held,nums[j:j+3])
  # Decode the tail of the isolated chapter independently. It must
  # equal the frame reached from the very start of the joined movie.
  part=fmt.folder/f'{a:04d}-{b-1:04d}.mp4'
  tail=decode_checksums(part,b-a-2,2)
  assert tail==nums[b-f-2:b-f],('tail',b,tail,nums[b-f-2:b-f])
  seen.append([a,b-1])
 (EVIDENCE/f'{fmt.name}-planes.csv').write_text('position,decoded_yuv_adler32\n'+
  ''.join(f'{i+f},{q}\n' for i,q in enumerate(nums)),encoding='utf8')
 return dict(positions=len(nums),different_checksums=len(set(nums)),longest_encoded_holds=spans[:20],
  independent_seeks=seen,static_end_variants=len(set(nums[2603:])) if fmt.full else None)
def picture(path,fmt,f):
 draw=('scale=w=iw:h=ih:in_color_matrix=bt709:in_range=tv:out_range=pc:'
 'flags=accurate_rnd+lanczos+full_chroma_int+full_chroma_inp,format=rgb24')
 cmd=seek_args(path,f-fmt.first)+['-an','-frames:v','1','-vf',draw,'-pix_fmt','rgb24',
  '-c:v','rawvideo','-threads:v','1','-f','rawvideo','pipe:1']
 return np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(fmt.height,fmt.width,3)
def poster_at(f,fmt):
 assert fmt.name=='final'
 path=ROOT/'poster.jpg';pixels=picture(fmt.output,fmt,f)
 Image.fromarray(pixels).save(path,quality=97,subsampling=0,optimize=True)
 saved=np.asarray(Image.open(path),np.int16)
 assert pixels.shape==saved.shape==(1080,1920,3)
 info=dict(frame=f,bytes=path.stat().st_size,sha256=identify(path),jpeg_mae=round(float(np.abs(saved-pixels).mean()),4),from_movie=identify(fmt.output))
 put(EVIDENCE/'poster.json',info)
 return info

def decoded_inks(fmt):
 from sensor import cv
 report=[]
 for f,p,top,bottom in [(146,FIRST,604,774),(196,LOST,604,774),(1248,FIXED,604,774),
   (1656,PAPER,787,947),(1912,PAPER,602,755),(2010,PAPER,602,755),(2095,PAPER,602,755),
   (2198,chosen_pair(2198),602,755),(2238,OTHER,602,755),(2303,OTHER,602,755),
   (2357,OTHER,602,755),(2400,OTHER,602,755)]:
  if not fmt.first<=f<fmt.first+fmt.count:continue
  pixels=picture(fmt.output,fmt,f)
  k=fmt.width/1920
  tile=pixels[round(k*top):round(k*bottom),round(k*496):round(k*1424)].astype('int16')
  data=[];modes=[]
  for x in p:
   y=rgb(x)
   inside=np.max(np.abs(tile-np.asarray(y)),axis=-1)<=13
   pixels=tile[inside]
   assert len(pixels)>80,(f,y,len(pixels))
   median=np.median(pixels,axis=0)
   actual=u24(*median)
   data.append((actual,len(pixels)))
   # Erode the selected interior by two source pixels. The mode here
   # estimates flat pigment with less influence from antialiased edges.
   border=max(1,round(2*k))*2+1
   solid=cv.erode(inside.astype('uint8'),np.ones((border,border),'uint8'))>0
   values=tile[solid].astype('int32')
   assert len(values)>0
   colors,counts=np.unique(values@np.array([65536,256,1],'int32'),return_counts=True)
   idx=np.argmax(counts)
   modes.append((int(colors[idx]),len(values),int(counts[idx])))
  a,b=data[0][0],data[1][0]
  report.append(dict(frame=f,authored_label=p.readout,designed=[web(p.ink),web(p.field)],decoded=[web(a),web(b)],
    population=[v[1] for v in data],observed_ratio=round(ratio(a,b),5),
    interior_mode=[web(v[0]) for v in modes],interior_count=[v[1] for v in modes],
    mode_count=[v[2] for v in modes],mode_ratio=round(ratio(*[v[0] for v in modes]),5)))
 return report

def hold(fmt):
 first=2603;n=2700-first
 path=fmt.output
 cmd=seek_args(path,first)+['-an','-frames:v',str(n),'-vf','extractplanes=y','-pix_fmt','gray',
  '-c:v','rawvideo','-threads:v','1','-f','rawvideo','pipe:1']
 stream=subprocess.Popen(cmd,stdout=subprocess.PIPE)
 boxes=[];change=[]
 k=fmt.width/1920;count=fmt.height*fmt.width
 try:
  for i in range(n):
   block=stream.stdout.read(count)
   assert len(block)==count,(len(block),count,i)
   y=np.frombuffer(block,np.uint8).reshape(fmt.height,fmt.width)
   xx=np.flatnonzero(np.max(y,axis=0)>103)
   yy=np.flatnonzero(np.max(y,axis=1)>103)
   bounds=(int(xx[0]),int(yy[0]),int(xx[-1])+1,int(yy[-1])+1)
   boxes.append(bounds)
   z=y[round(k*465):round(k*615),round(k*650):round(k*1270)].astype('int16')
   if not i:reference=z
   diff=np.abs(z-reference)
   change.append([round(float(np.mean(diff)),6),int(np.max(diff))])
  stream.stdout.close()
  assert stream.wait()==0
 except BaseException:
  stream.terminate();stream.wait();raise
 centers=[((l+r)*.5/k,(t+b)*.5/k) for l,t,r,b in boxes]
 error=max(max(abs(x-960),abs(y-540)) for x,y in centers)
 assert error<=2.1,(error,set(boxes))
 return dict(first=first,count=n,seconds=n/60,bounds=sorted(set(boxes)),center_error_native_px=error,
  mean_absolute_change_max=max(t[0] for t in change),largest_pixel_error=max(t[1] for t in change))
def inspect_cut(fmt,poster=None):
 assert in_gate()
 guard.budget(ROOT,10)
 path=fmt.output
 print('Checking',path.name,'at',now(),flush=True)
 result={'file':path.name,'timestamp':now(),'bytes':path.stat().st_size,'sha256':identify(path)}
 result['parameters']=shape_check(path,fmt,fmt.count)
 result['container']=boxes(path)
 result['sps']=codec(path)
 result['packets']=packet_check(path,fmt)
 data=probe(path);data['format'].pop('filename')
 put(EVIDENCE/f'{fmt.name}-ffprobe.json',data)
 assert len(data['streams'])==2 and float(data['format']['start_time'])==0.
 assert abs(float(data['format']['duration'])-fmt.count/60.)<.000002
 result['video']=checks(path,fmt)
 print('Picture',result['video'],flush=True)
 if fmt.full:result['closing_signature']=hold(fmt)
 guard.budget(ROOT,10)
 program=read_program(path,0,fmt.count/60)
 assert np.isfinite(program).all() and len(program)==fmt.count*FRAME
 result['audio']=meters(path)
 result['samples']=meter_points(program,fmt.first)
 if fmt.full:assert -15.<=result['audio']['i']<=-14. and result['audio']['tp']<=-1.2
 del program
 print('Listening',result['audio'],flush=True)
 hits=contacts(path,fmt.name,fmt.count,fmt.first)
 result['matches']={k:sum(r['evidence']==k for r in hits) for k in ('match','weak','ambiguous')}
 result['mono_matches']=sum(r['evidence']=='match' for r in pick(DIR/f'{fmt.name}-mono-sync.json'))
 if fmt.name=='final':
  assert result['bytes']<85*1024**2
  assert result['video']['static_end_variants']==1
  assert result['closing_signature']['largest_pixel_error']==0
  assert [(r['frame'],r['action']) for r in hits]==[(r['frame'],r['action']) for r in pick(ROOT/'cues.json')]
  put(ROOT/'matches.json',hits)
  if poster is not None:result['poster']=poster_at(poster,fmt)
 if fmt.name in ('proof','final'):result['colors']=decoded_inks(fmt)
 result['completed']=now()
 put(EVIDENCE/f'{fmt.name}-check.json',result)
 print(json.dumps({k:v for k,v in result.items() if k not in ('samples','packets','colors')},indent=1),flush=True)
 return result
if __name__=='__main__':
 assert in_gate()
 fmt=FORMATS[sys.argv[1]]
 if len(sys.argv)>2 and sys.argv[2]=='poster':print(poster_at(int(sys.argv[3]),fmt))
 else:inspect_cut(fmt,int(sys.argv[2]) if len(sys.argv)>2 else None)

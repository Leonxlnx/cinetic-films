"""Container, elementary stream, timing, playback evidence and sound checks.
Decoding is strict. Frames flow through a bounded pipe. The final poster is
read from the compressed stream at its native presentation position.
"""
from expose import *
import proofbook,transport,isolate,cadenzas,phasecheck
from build import HIDDEN,MUSIC,AUDIO,PREMIX,WORK,digest,log
import os,subprocess,re,struct,collections
from fractions import Fraction
POSTER=2370
DETAILS=[
 [148,792,507],[225,1357,547],[416,379,551],
 [713,1601,491],[880,650,540],[972,887,479],[1293,1063,782],[1680,781,721],
 [1693,1263,493],[1750,1095,498],[1768,956,306],[1792,734,567],
 [2111,1178,523],[2249,625,577],[2486,960,527]]
READING=[0,5,41,70,100,119,145,176,213,225,249,279,322,349,395,428,480,
 528,588,649,683,713,755,792,815,844,887,906,971,1003,1049,1089,1132,
 1200,1260,1284,1319,1376,1391,1421,1449,1467,1516,1558,1580,1607,1626,1656,1680,
 1686,1692,1708,1739,1748,1754,1767,1777,1788,1805,1839,1850,1885,1933,1958,
 1986,2017,2070,2108,2132,2206,2249,2270,2326,2350,2370,2460,2487,2517,
 2544,2559,2589,2699]
def ff(args,**kw):
 return subprocess.run(['ffmpeg','-hide_banner','-nostdin',*map(str,args)],
      check=True,capture_output=True,**HIDDEN,**kw)
def probe(path,*options):
 cmd=['ffprobe','-v','error',*options,'-of','json',str(path)]
 return json.loads(subprocess.check_output(cmd,**HIDDEN))
def boxes(path):
 # Read top-level lengths, then the actual color atom in the visual sample entry.
 result=[]
 with path.open('rb') as f:
  while True:
   addr=f.tell()
   header=f.read(8)
   if not header:break
   length,name=struct.unpack('>I4s',header)
   if length==1:length=struct.unpack('>Q',f.read(8))[0]
   if length==0:length=path.stat().st_size-addr
   if length<8:raise ValueError('Malformed MP4 atom')
   result.append([name.decode(),addr,length])
   if name==b'moov':table=f.read(length-8)
   f.seek(addr+length)
 assert result[-1][1]+result[-1][2]==path.stat().st_size
 names=[row[0] for row in result]
 pos=table.index(b'colrnclx')
 cp,trc,mc,full=struct.unpack('>HHHB',table[pos+8:pos+15])
 return dict(atoms=result,faststart=names.index('moov')<names.index('mdat'),
    color_atom='nclx',nclx=[cp,trc,mc,(full>>7)&1])
def annexb(path):
 # Strip all container metadata. Read VUI values from the actual H.264 SPS.
 data=ff(['-v','error','-i',path,'-map','0:v:0','-c:v','copy','-frames:v','1',
          '-bsf:v','h264_mp4toannexb','-f','h264','pipe:1']).stdout
 cmd=['ffprobe','-v','error','-f','h264','-i','pipe:0','-show_streams','-of','json']
 return json.loads(subprocess.check_output(cmd,input=data,**HIDDEN))['streams'][0]
def video_claims(v):
 keys=('codec_name','codec_tag_string','profile','level','color_range','color_space',
       'color_transfer','color_primaries','chroma_location','field_order','sample_aspect_ratio',
       'display_aspect_ratio','pix_fmt','width','height','time_base','avg_frame_rate',
       'r_frame_rate','start_time','duration','duration_ts','nb_frames','nb_read_packets','bit_rate')
 return {k:v[k] for k in keys if k in v}
def structure(p,path):
 source=probe(path,'-count_packets','-show_format','-show_streams')
 tracks=source['streams'];fmt=source['format']
 assert len(tracks)==2
 v=next(i for i in tracks if i['codec_type']=='video')
 a=next(i for i in tracks if i['codec_type']=='audio')
 tab=boxes(path)
 assert tab['faststart'] and tab['nclx']==[1,1,1,0],tab
 raw=annexb(path)
 for track in (v,raw):
  assert track['codec_name']=='h264' and track['profile']=='High',track
  assert track['width']==p.width and track['height']==p.height
  assert track['pix_fmt']=='yuv420p' and track['field_order']=='progressive',track
  assert track['level']==int(p.level.replace('.','')) and track['sample_aspect_ratio']=='1:1'
  assert track['color_range']=='tv',track
  assert all(track[k]=='bt709' for k in ['color_transfer','color_primaries','color_space']),track
 assert float(fmt['start_time'])==float(v['start_time'])==float(a['start_time'])==0.
 assert int(v['nb_frames'])==int(v['nb_read_packets'])==p.count
 for item in (fmt,v,a):
  allowance=.0011 if p.name=='proof' else .000001
  assert abs(float(item['duration'])-p.seconds)<allowance,(item['duration'],p.seconds)
 assert Fraction(v['r_frame_rate'])==Fraction(v['avg_frame_rate'])==FPS
 assert v['time_base']=='1/60000'
 assert a['codec_name']=='aac' and a['channels']==2 and a['channel_layout']=='stereo'
 assert int(a['sample_rate'])==48000
 assert 185000<=int(a['bit_rate'])<=302000,a['bit_rate']
 tags=fmt.get('tags',{})
 assert 'DeepL' in tags['title'] and 'Scott Buckley' in tags['description'],tags
 for entry in [fmt,*tracks]:
  for key,val in entry.get('tags',{}).items():
   # Drive letters require a boundary. Public credit URLs may contain https://.
   assert not re.search(r'(?<![\w])[a-zA-Z]:[\\/]|[/\\](?:Users|projects|home)[/\\]',val),key
 info={k:a.get(k) for k in ('codec_name','profile','sample_rate','channels','channel_layout',
            'start_time','duration','duration_ts','time_base','nb_read_packets','bit_rate')}
 return dict(video=video_claims(v),VUI=video_claims(raw),audio=info,layout=tab,
       duration=fmt['duration'],metadata=tags)
def cadence(p,path):
 pkts=probe(path,'-select_streams','v:0','-show_packets','-show_entries',
        'packet=pts,dts,duration,flags')['packets']
 assert len(pkts)==p.count
 pts=sorted(int(o['pts']) for o in pkts)
 assert pts==list(range(0,p.count*1000,1000))
 dts=[int(o['dts']) for o in pkts]
 assert all(y-x==1000 for x,y in zip(dts,dts[1:]))
 assert all(int(o['duration'])==1000 for o in pkts)
 keys=sorted(int(o['pts'])//1000+p.start for o in pkts if 'K' in o['flags'])
 gaps=[j-i for i,j in zip(keys,keys[1:]+[p.stop])]
 assert keys[0]==p.start and max(gaps)<=120
 if p.start==0:
  assert all(t in keys for t in (*HARD_CUTS,HOLD)),keys
 return dict(packets=len(pkts),pts_start=pts[0],pts_last=pts[-1],step=1000,
             ticks_per_second=60000,key_frames=keys,max_gop=max(gaps))
def tiny_frame(pipe,buf):
 remain=memoryview(buf).cast('B')
 while remain:
  k=pipe.readinto(remain)
  if not k:return False
  remain=remain[k:]
 return True
def board(path,target,points,width=384):
 if not points:return
 cols=3 if width>400 else 4
 rh=round(width*9/16)
 s=sk.Surface((width+7)*cols+7,(rh+28)*math.ceil(len(points)/cols)+7)
 c=s.getCanvas();c.clear(0xffc7dae7)
 for i,num in enumerate(points):
  x=7+(width+7)*(i%cols);y=7+(rh+28)*(i//cols)
  img=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(path/(str(num)+'.png'))))
  c.drawImageRect(img,sk.Rect.MakeXYWH(x,y,width,rh),sk.SamplingOptions(sk.FilterMode.kLinear))
  U('%04d    %.3f s'%(num,num/FPS),13,x+2,y+rh+10,500,align=0).draw(c,NAVY)
 save(s,target)
def runs(points):
 sets=[]
 for i in points:
  if not sets or i>sets[-1][1]+1:sets.append([i,i])
  else:sets[-1][1]=i
 return sets
def bbox(frame):
 fg=cv.inRange(frame,(0,0,0),(163,163,163))
 x,y,w,h=cv.boundingRect(fg)
 return (x,y,w,h)
def screening(p,path,folder):
 # Stream checked 60p decode in presentation order. Delta measurements use
 # a separate small receiver, without dropping or interpolating any frames.
 seen=[i for i in READING if p.start<=i<p.stop]
 rails=proofbook.ranges(p)
 extras=proofbook.beat_strips(p)
 selected=proofbook.requests(rails).union(seen)
 for row in extras.values():selected.update(row)
 w=384;h=216
 a=np.empty((h,w,3),np.uint8);b=np.empty_like(a)
 check=['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-err_detect','explode',
  '-threads','2','-filter_threads','1','-i',str(path),'-map','0:v:0','-an','-sn',
  '-vf',f'scale={w}:{h}:in_range=tv:out_range=full:in_color_matrix=bt709:flags=area,format=bgr24',
  '-fps_mode:v','passthrough','-c:v','rawvideo','-threads:v','1','-f','rawvideo','pipe:1']
 count=0;audit=[];holds=[];empty=[];jumps=[];flicker=[];contrast=[]
 checklog=folder/'strict-check.log'
 with checklog.open('wb') as err:
  proc=subprocess.Popen(check,stdout=subprocess.PIPE,stderr=err,**HIDDEN)
  try:
   while tiny_frame(proc.stdout,a):
    f=p.start+count
    if count%380==0:guard.budget(ROOT,10)
    if f in selected:assert cv.imwrite(str(folder/(str(f)+'.png')),a)
    # Component range would mistake a uniform navy field for ink.
    low,top,*_=cv.minMaxLoc(cv.cvtColor(a,cv.COLOR_BGR2GRAY))
    contrast.append((int(top-low),f))
    if top-low<35:empty.append(f)
    if count:
     d=cv.absdiff(a,b)
     n=cv.cvtColor(d,cv.COLOR_BGR2GRAY)
     maxdiff=int(n.max())
     mad=round(cv.mean(n)[0],5)
     changed=round(cv.countNonZero(cv.compare(n,8,cv.CMP_GT))/(w*h),6)
     if maxdiff==0:holds.append(f)
     if changed>.70:jumps.append(f)
     if f>HOLD:flicker.append((maxdiff,mad,changed))
     audit.append([f,maxdiff,mad,changed])
    a,b=b,a
    count+=1
  finally:
   proc.stdout.close()
   result=proc.wait()
 assert result==0 and not checklog.stat().st_size,checklog.read_text(errors='replace')[-1000:]
 assert count==p.count and not empty,(count,p.count,empty)
 log(folder/'paired-deltas.json',audit)
 for i in range(0,len(seen),16):board(folder,folder/f'review-{i//16}.png',seen[i:i+16])
 for name,points in extras.items():board(folder,folder/(name+'.png'),points,width=365 if name!='opening' else 304)
 expected=[i for i in HARD_CUTS if p.start<i<p.stop and i!=2559]
 assert jumps==expected,(jumps,expected)
 rows=proofbook.collect(rails,folder,audit)
 summary=dict(strict_decode=True,decoded=count,blank_frames=empty,horizontal_fields=jumps,
  contact_rows=rows,least_luma_contrast=sorted(contrast)[:10],
  max_changed=max(row[3] for row in audit),still_intervals=runs(holds),
  reference_scale=[w,h],earliest_sample=p.start,latest_sample=p.stop-1)
 if flicker:
  summary.update(hold_first=HOLD,hold_length=DURATION-HOLD,hold_seconds=(DURATION-HOLD)/FPS,
   hold_peak_code=max(i[0] for i in flicker),
   hold_peak_abs_mean=max(i[1] for i in flicker),hold_peak_changed=max(i[2] for i in flicker))
 return summary
def stills(p,path,folder):
 points=set(x[0] for x in DETAILS)|{0,41,70,777,1048,1199,1200,1329,1449,1670,1774,1777,1889,1986,2145,2350,POSTER,2517,2589,2699}
 points.update((24,752,753,754,792,793,848,866,870,874,877,884,890,920,933,934,939,948,951,958,973,985,986,992,993,994))
 chosen=sorted(i for i in points if p.start<=i<p.stop)
 wanted='+'.join(f'eq(n\\,{i-p.start})' for i in chosen)
 vf=(f'select={wanted},scale=in_range=tv:out_range=full:in_color_matrix=bt709:'
  'flags=accurate_rnd+full_chroma_int+lanczos,format=bgr24')
 cmd=['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-err_detect','explode','-threads','2',
  '-filter_threads','1','-i',str(path),'-map','0:v:0','-vf',vf,'-fps_mode:v','passthrough',
  '-an','-c:v','rawvideo','-threads:v','1','-f','rawvideo','pipe:1']
 output=folder/'details';output.mkdir(exist_ok=True)
 tiles=isolate.Tiles(p,DETAILS)
 a=np.empty((p.height,p.width,3),np.uint8);raw=None;measurements={}
 stream=subprocess.Popen(cmd,stdout=subprocess.PIPE,**HIDDEN)
 try:
  for f in chosen:
   assert tiny_frame(stream.stdout,a),f
   cv.imwrite(str(output/f'{f}.png'),a)
   tiles.observe(f,a)
   if f==POSTER and p.name=='final':
    # Direct decoded presentation frame, full chroma interpolation, 4:4:4 JPEG.
    dest=ROOT/'poster.jpg';flags=[cv.IMWRITE_JPEG_QUALITY,97]
    if hasattr(cv,'IMWRITE_JPEG_SAMPLING_FACTOR_444'):
     flags+=[cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    assert cv.imwrite(str(dest),a,flags)
    measurements['poster']=dict(frame=f,bytes=dest.stat().st_size,sha256=digest(dest))
   if f==HOLD:raw=a.copy()
   if f==DURATION-1:
    l,t,w,h=bbox(a);dx=l+w/2-p.width/2;dy=t+h/2-p.height/2
    assert max(abs(dx),abs(dy))<=1.5,(dx,dy)
    delta=cv.absdiff(raw,a)
    measurements['signature']=dict(frame=f,bbox=[l,t,w,h],center_error=[dx,dy],
     corner=a[0,0].tolist(),endpoint_peak=int(delta.max()),endpoint_abs_mean=round(float(delta.mean()),6))
    assert float(delta.mean())<.2
    measurements['signature'].update(isolate.mark_check(a,raw))
  assert not stream.stdout.read(1)
 finally:
  stream.stdout.close()
  code=stream.wait()
 assert code==0,code
 tiles.proof(folder)
 return measurements
def held_pixels(path):
 # Count equal complete, unscaled YUV pictures after the closed GOP
 # boundary on the first still frame. This separates exact decoded
 # repetition from tiny codec differences at the first I/P change.
 data=ff(['-v','error','-xerror','-threads','2','-ss',f'{HOLD/FPS:.9f}',
     '-filter_threads','1','-i',path,'-map','0:v:0','-an','-fps_mode:v','passthrough',
     '-c:v','rawvideo','-threads:v','1','-f','framemd5','pipe:1'])
 samples=[line.rsplit(',',1)[1].strip() for line in data.stdout.decode().splitlines()
          if line.strip() and not line.startswith('#')]
 n=0
 for token in reversed(samples):
  if token!=samples[-1]:break
  n+=1
 return dict(checked=len(samples),different_plates=len(set(samples)),
  final_run=n,first_exact=DURATION-n,seconds_exact=round(n/FPS,6))
def copy_hash(path):
 return ff(['-v','error','-i',path,'-map','0:a:0','-c:a','copy','-f','hash',
  '-hash','sha256','pipe:1']).stdout.decode().strip()
def soundcheck(p,path,folder):
 import mixroom as mix
 data=ff(['-v','error','-xerror','-err_detect','explode','-threads','1','-filter_threads','1',
  '-i',path,'-map','0:a:0','-c:a','pcm_f32le','-f','f32le','pipe:1']).stdout
 y=np.frombuffer(data,dtype='<f4').reshape(-1,2)
 required=p.count*800
 padding=len(y)-required
 assert 0<=padding<1024,(len(y),required)
 y=y[:required]
 assert np.all(np.isfinite(y))
 result={'decoded_samples':len(y)+padding,'program_samples':required,'padding':padding,
  'peak_dbfs':round(float(mix.invdb(mix.peak(y))),3),'strict_audio_decode':True}
 result['transport']=transport.transport(y,PREMIX,p,folder)
 result['reading']=cadenzas.chart(p,folder,y)
 summary=ff(['-v','info','-nostats','-threads','1','-filter_threads','1',
  '-i',path,'-map','0:a:0','-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'])
 meter=summary.stderr.decode('utf-8','replace').rsplit('Summary:',1)[-1]
 (folder/'ebu.txt').write_text(meter,encoding='utf-8')
 for name,k in [('I','LUFS'),('LRA','LU'),('Peak','dBFS')]:
  pattern=rf'\b{re.escape(name)}:\s*([0-9.\-]+)\s*{k}'
  result['ebu_'+name]=float(re.search(pattern,meter).group(1))
 if p.name!='proof':
  source=copy_hash(AUDIO);result['stream_copy']=source==copy_hash(path)
  assert result['stream_copy']
  guard.budget(ROOT,10)
  result.update(mix.meter(y))
  assert -15<=result['lufs']<=-14 and result['dbtp_4x']<=-1.2,result
  assert result['ebu_Peak']<=-1.2
  assert result['correlation']>0.
  found=mix.direct(y,MUSIC)
  result['matches']=dict(collections.Counter(r['evidence'] for r in found))
  result['largest_direct_delay_ms']=max(abs(o['delay_ms']) for o in found if o['evidence']=='match')
  log(folder/'arrivals.json',found)
  result['phase_check']=phasecheck.report(y,MUSIC,folder,found)
  if p.name=='final':
   log(ROOT/'matches.json',found)
   log(ROOT/'cues.json',[dict(frame=a['frame'],action=a['action']) for a in found])
   log(ROOT/'details.json',DETAILS)
 return result
def audit(p,path):
 import score_contacts
 score_contacts.refresh()
 guard.budget(ROOT,10)
 folder=ROOT/'review'/p.name
 folder.mkdir(exist_ok=True)
 print('Probing the file and elementary stream.',flush=True)
 report={'name':p.path.name,'bytes':path.stat().st_size,'sha256':digest(path),
   'source_start':p.start,'source_stop':p.stop}
 if report['bytes']>=85*1024**2:raise ValueError('Review the delivery size.')
 report['streams']=structure(p,path)
 report['cadence']=cadence(p,path)
 log(folder/'streams.json',report)
 print('Strict, sequential picture inspection.',flush=True)
 report['decode']=screening(p,path,folder)
 report.update(stills(p,path,folder))
 if p.name=='final':report['signature']['decoded_hold']=held_pixels(path)
 print('Decoded stereo, mono and direct contacts.',flush=True)
 report['meter']=soundcheck(p,path,folder)
 report['status']='passed'
 log(WORK/(p.name+'-verified.json'),report)
 print('Motion',report['decode']['decoded'],'positions. Size',report['bytes'],flush=True)
 print('Audio',report['meter'],flush=True)
 return report


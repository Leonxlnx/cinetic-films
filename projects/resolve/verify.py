"""Independent checks for the rendered picture and audio.

All video frames are decoded with fail-on-error. The contact sheets are extra
outputs from that pass and a sparse pass at native resolution. No test requires
a browser session, screenshots of a live application or a network connection.
"""
from studio import *
from render import DATA,COMMON,PROMPT_IN,PROMPT_OUT,LOCK,FRAMES,TEST,CUT,CLOSE,info,filehash,write_json
import subprocess as sp
import hashlib,json,struct,re,csv
from collections import Counter

REVIEW=R/'review'
POSTER=58
PROBE_WIDTH=352
LEARN=[0,58,144,177,221,344,455,554,616,738,784,836,870,909,951,999,1074,1104,1192,1274,
       1365,1421,1487,1541,1590,1657,1693,1714,1726,1752,1804,1899,1973,2029,2106,2166,POSTER,
       2221,2294,2325,2349,2390,2421,2498,2549,2584,2592,2699]
SEEK=[58,476,477,854,855,860,861,967,1434,1719,2304,2305,2419,2592,2699]
PREVIEW_HANDOFF=[757,782,803,819,830,838,849,860,861,879,903,930,950,966,967,1006,1069,1075,1098,1144]
PROOF_HANDOFF=[1453,1472,1497,1516,1528,1541,1562,1602,1622,1655,1665,1682,1696,1705,1714,1724,1733,1745,1764,1788]
FILE_HANDOFF=[363,381,388,393,399,404,411,416,423,431,438,449,464,478,486,493,501,509,515,522,529,537,547,569]
TIP_HANDOFF=[1559,1603,1616,1626,1635,1642,1651,1658,1663,1669,1676,1684]
CLOSE_HANDOFF=[2310,2317,2324,2332,2348,2367,2380,2418,2486,2497,2517,2539,2544,2552,2561,2572,2583,2592,2610,2699]
def ff(args,stderr=None):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode','-threads','2','-filter_threads','1']+
                        [str(x) for x in args],stderr=stderr)
def sha(b):return hashlib.sha256(b).hexdigest()
def pack_header(path):
 boxes=[]
 with path.open('rb') as fp:
  while True:
   top=fp.tell();hdr=fp.read(8)
   if len(hdr)<8:break
   size,name=struct.unpack('>I4s',hdr)
   if size==1:size=int.from_bytes(fp.read(8),'big')
   if size==0:size=path.stat().st_size-top
   if size<8:raise ValueError((path,top,'invalid atom size'))
   if name==b'moov':
    meta=fp.read(size-8)
    pos=meta.find(b'colrnclx')
    assert pos>0,'Missing NCLX atom'
    values=struct.unpack('>HHHB',meta[pos+8:pos+15])
   boxes.append(name.decode('ascii'))
   fp.seek(top+size)
 assert boxes.index('moov')<boxes.index('mdat')
 assert values[:3]==(1,1,1) and values[3]&128==0,values
 return dict(atoms=boxes,nclx=list(values))
def video_headers(path):
 z=ff(['-i',path,'-map','0:v:0','-c:v','copy','-bsf:v','h264_mp4toannexb','-f','h264','pipe:1'])
 # Remove the container before probing. This isolates SPS/VUI information
 # from the matching nclx in the MP4 sample description.
 raw=['ffprobe','-v','error','-threads','1','-show_entries','stream=codec_name,pix_fmt,color_range,color_space,color_transfer,color_primaries',
      '-of','json','-f','h264','-i','pipe:0']
 tags=json.loads(sp.check_output(raw,input=z))['streams'][0]
 assert tags['codec_name']=='h264' and tags['pix_fmt']=='yuv420p'
 assert tags['color_range']=='tv' and all(tags[k]=='bt709' for k in ('color_space','color_transfer','color_primaries')),tags
 types=Counter();params={7:set(),8:set()}
 starts=list(re.finditer(b'\x00\x00(?:\x00)?\x01',z))
 for i,m in enumerate(starts):
  addr=m.end()
  kind=z[addr]&31
  types[kind]+=1
  if kind in (7,8):
   end=starts[i+1].start() if i+1<len(starts) else len(z)
   params[kind].add(sha(z[addr:end].rstrip(b'\x00')))
 if not all(len(k)==1 for k in params.values()):raise ValueError(('Parameter sets change',params))
 return dict(vui=tags,sps=next(iter(params[7])),pps=next(iter(params[8])),sps_count=types[7],pps_count=types[8],idr_count=types[5])
def packet_summary(path,expected=2700,joined=True):
 probe=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts,dts,duration,flags','-of','json',str(path)])
 records=json.loads(probe)['packets']
 assert len(records)==expected,len(records)
 dts=[int(p['dts']) for p in records]
 assert all(b-a==1000 for a,b in zip(dts,dts[1:])), 'Nonuniform decode time'
 pts=sorted(int(p['pts']) for p in records)
 assert pts==list(range(0,1000*expected,1000)), 'Missing or repeated presentation time'
 durations=Counter(int(p['duration']) for p in records)
 assert list(durations)==[1000],durations
 starts=[int(p['pts'])//1000 for p in records if 'K' in p['flags']]
 assert 0 in starts and (not joined or set([PROMPT_IN,PROMPT_OUT,COMMON])<=set(starts))
 return dict(frames=len(records),timebase='1/60000',frame_delta=1000,keyframes=sorted(starts),dts_min=dts[0],dts_max=dts[-1])
def packets_sound(path,count):
 raw=sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_packets','-show_entries',
                      'packet=pts,dts,duration,side_data_list','-of','json',str(path)])
 records=json.loads(raw)['packets']
 first=records[0]
 skip=sum(int(d.get('skip_samples',0)) for d in first.get('side_data_list',[]))
 assert first['pts']+skip==0 and all(p['pts']==p['dts'] for p in records)
 assert all(p['pts']+p['duration']==q['pts'] for p,q in zip(records,records[1:]))
 tail=records[-1]
 assert tail['pts']+tail['duration']==count*800,(tail,count)
 assert all(p['duration']==1024 for p in records[:-1]) and 0<tail['duration']<=1024
 return dict(packets=len(records),priming_samples=skip,final_packet_duration=tail['duration'],presentation_samples=count*800)
def checkmeta(path,width=1920,expected=FRAMES,joined=True):
 z=info(path)
 assert len(z['streams'])==2
 v,a=z['streams']
 status={}
 assert v['codec_name']=='h264' and v['profile']=='High'
 assert v['pix_fmt']=='yuv420p' and v['field_order']=='progressive' and v['sample_aspect_ratio']=='1:1'
 assert int(v['width'])==width and int(v['height'])==width*9//16
 assert v['r_frame_rate']=='60/1' and v['avg_frame_rate']=='60/1'
 assert v['time_base']=='1/60000' and int(v['duration_ts'])==expected*1000
 assert all(v[tag]=='bt709' for tag in ('color_space','color_transfer','color_primaries'))
 assert v['color_range']=='tv'
 assert int(v['start_pts'])==0 and int(a['start_pts'])==0 and abs(float(z['format']['start_time']))<1e-8
 assert a['codec_name']=='aac' and a['profile']=='LC' and int(a['sample_rate'])==48000
 assert a['channels']==2 and a['channel_layout']=='stereo' and int(a['duration_ts'])==expected*800
 assert abs(float(z['format']['duration'])-expected/60)<2e-6
 assert int(v['nb_frames'])==expected
 tags=z['format']['tags']
 assert 'independent' in (tags.get('title','')+tags.get('description','')).casefold()
 assert 'Music: Trailer by Alexander Nakarada' in tags['comment']
 assert not any(token in str(tags).lower() for token in ('d:\\','d:/','e:\\','e:/','users\\','file://'))
 status['bytes']=path.stat().st_size
 status['sha256']=filehash(path)
 status['video']={k:v[k] for k in ['codec_name','profile','width','height','pix_fmt','field_order','sample_aspect_ratio','color_space',
                                    'color_range','color_transfer','color_primaries','avg_frame_rate','start_time','duration','nb_frames','bit_rate']}
 status['audio']={k:a[k] for k in ['codec_name','profile','sample_rate','channels','bit_rate','start_time','duration','duration_ts']}
 status['title']=tags['title']
 status.update(pack_header(path))
 status.update(video_headers(path))
 status['timing']=packet_summary(path,expected,joined)
 status['sound_timing']=packets_sound(path,expected)
 return status
def music_check(path):
 args=['ffmpeg','-v','info','-nostdin','-xerror','-err_detect','explode','-threads','1','-filter_threads','1','-i',str(path),
       '-vn','-sn','-dn','-af','loudnorm=I=-14.5:TP=-1.2:LRA=11:print_format=json','-f','null','-']
 proc=sp.run(args,stdout=sp.DEVNULL,stderr=sp.PIPE,check=True)
 report=proc.stderr.decode('utf-8','replace')
 loc=report.rfind('{')
 vals=json.loads(report[loc:report.find('}',loc)+1])
 stats={k:float(vals[k]) for k in ('input_i','input_lra','input_tp','input_thresh')}
 stats['aac_sha256']=sha(ff(['-i',path,'-vn','-map','0:a:0','-c:a','copy','-f','adts','pipe:1']))
 print(path.name,'AAC meters',stats,flush=True)
 return stats
def score_events():
 # Supplement edited-reference timing with independent short-window energy
 # evidence on the music recording. Attack estimates are quantized at 5 ms.
 import mix
 from scipy.signal import find_peaks
 from onsets import source
 guard.budget(R,10)
 a=source()
 bins=np.lib.stride_tricks.sliding_window_view(a,256)[::60]
 amp=np.abs(np.fft.rfft(bins*np.hanning(256).astype('float32')))
 flux=np.clip(np.diff(np.sqrt(amp),axis=0),0,None).sum(1)
 pk=find_peaks(flux,distance=30,prominence=np.percentile(flux,77))[0]
 at=pk/200.+.012
 rows=[]
 for f,action in mix.SCORE_MARKS:
  when=f/60
  prior=[offset for start,offset in mix.music_ranges() if when>=start-.019][-1]
  pos=round(48000*prior)/48000.+when
  index=int(np.argmin(np.abs(at-pos)))
  rows.append(dict(frame=f,action=action,source_s=round(pos,6),estimate_s=round(float(at[index]),3),
                   estimate_minus_picture_ms=round((float(at[index])-pos)*1000,3)))
 write_json(REVIEW/'music-events.json',rows)
 print('Nearest source attacks (ms)',[(r['frame'],r['estimate_minus_picture_ms']) for r in rows],flush=True)

def fpfilter(width=PROBE_WIDTH):
 h=width*9//16
 return f'scale={width}:{h}:flags=area:in_color_matrix=bt709:out_range=full,format=bgr24'
def cmd_stream(path,filters):
 return ['ffmpeg','-v','error','-nostdin','-xerror','-err_detect','explode','-threads','2','-filter_threads','1','-i',str(path),
         '-map','0:v:0','-an','-sn','-dn','-vf',filters,'-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','pipe:1']
def images(path,filters,width,height,count):
 proc=sp.Popen(cmd_stream(path,filters),stdout=sp.PIPE,bufsize=2**20)
 size=width*height*3
 try:
  for i in range(count):
   if i%240==0:guard.budget(R,10)
   b=proc.stdout.read(size)
   if len(b)!=size:raise IOError('Short decode at frame '+str(i))
   yield np.frombuffer(b,dtype=np.uint8).reshape((height,width,3))
  if proc.stdout.read(1):raise IOError('Extra frame after frame count')
 finally:
  proc.stdout.close()
  ret=proc.wait()
  if ret:raise OSError(f'Strict decode failed ({ret})')
def repeat_runs(diff,limit=.04):
 rows=[];start=None
 for i,v in enumerate(diff+[limit+1]):
  if i and v<limit and start is None:start=i-1
  if v>=limit and start is not None:
   if i-start>=14:rows.append([start,i-1])
   start=None
 return rows
def sheet(name,pictures,order,cols=4,w=PROBE_WIDTH):
 h=w*9//16
 order=[f for f in order if f in pictures]
 if not order:return
 rows=(len(order)+cols-1)//cols
 out=np.full((rows*(h+17),w*cols,3),34,np.uint8)
 for i,f in enumerate(order):
  y=(i//cols)*(h+17);x=(i%cols)*w
  im=pictures[f]
  if im.shape[1]!=w:im=cv.resize(im,(w,h),interpolation=cv.INTER_AREA)
  out[y:y+h,x:x+w]=im
  cv.putText(out,str(f),(x+6,y+h+13),cv.FONT_HERSHEY_DUPLEX,.414,(245,245,245),1,cv.LINE_AA)
 store(name+'.jpg',out,97)
def seekframe(path,frame,width=PROBE_WIDTH):
 seconds=max(0.,frame/60.-.00002)
 z=ff(['-ss','%.8f'%seconds,'-i',path,'-an','-sn','-dn','-map','0:v:0','-vf',fpfilter(width),
       '-frames:v','1','-pix_fmt','bgr24','-f','rawvideo','pipe:1'])
 return np.frombuffer(z,np.uint8).reshape((width*9//16,width,3))
def trace(path,expected=2700,offset=0):
 name=path.stem
 width=PROBE_WIDTH;height=width*9//16
 needed=set(LEARN+PREVIEW_HANDOFF+PROOF_HANDOFF+CLOSE_HANDOFF+SEEK+FILE_HANDOFF+TIP_HANDOFF)
 if name=='proof':
  needed.update(range(1661,1757,4))
 if name in ('public-close','public-share'):needed.update(range(2520,2598,4))
 hist=hashlib.sha256()
 pictures={};prev=None;earlier=None
 dist=[];change=[]
 data=[]
 for i,im in enumerate(images(path,fpfilter(),width,height,expected)):
  f=i+offset
  if f in needed:pictures[f]=im
  if f<PROMPT_IN or PROMPT_OUT<=f<COMMON:hist.update(im.data)
  if prev is None:step1=0.;area1=0.
  else:
   d=cv.absdiff(im,prev)
   step1=float(np.mean(d))
   area1=float(np.mean(np.maximum.reduce(cv.split(d))>18))*100
  dist.append(step1)
  if not i%6:
   area6=0.
   if earlier is not None:
    diff=cv.absdiff(im,earlier)
    area6=float(np.mean(np.maximum.reduce(cv.split(diff))>=22))*100.
   change.append((f,area6));earlier=im
  data.append((f,round(step1,5),round(area1,4),round(area6,4) if not i%6 else ''))
  prev=im
 with (REVIEW/(name+'-trace.csv')).open('w',newline='',encoding='utf-8') as fp:
  w=csv.writer(fp)
  w.writerow(['frame','mean_abs_change','changed_percent','six_frames_percent'])
  w.writerows(data)
 changes=[]
 for pair in sorted(change,key=lambda p:-p[1]):
  if all(abs(pair[0]-v[0])>35 for v in changes):changes.append([pair[0],round(pair[1],3)])
  if len(changes)==10:break
 status=dict(decoded=expected,common_rgb_hash=hist.hexdigest(),low_motion=repeat_runs(dist),largest_changes=changes)
 if offset==0 and expected==2700:
  status['locked_max_mean_delta']=round(max(dist[LOCK+1:]),5)
  status['locked_avg_mean_delta']=round(float(np.mean(dist[LOCK+1:])),5)
  status['uniform_tail_positions']=FRAMES-LOCK
  status['tail_change_pct']=max(v[2] for v in data[LOCK+1:])
  tests=[]
  for f in SEEK:
   sought=seekframe(path,f)
   tests.append([f,int(cv.norm(sought,pictures[f],cv.NORM_INF))])
  status['seek_test']=tests
  if any(k>1 for f,k in tests):raise ArithmeticError(('Seek differed from decode',tests))
 if path.name!='public-share.mp4':
  sheet(name+'-all',pictures,sorted(set(LEARN)),4,304)
  sheet(name+'-acts',pictures,PREVIEW_HANDOFF,4,272)

  sheet(name+'-join',pictures,PROOF_HANDOFF,4,272)
  if name=='proof':sheet(name+'-iron',pictures,range(1661,1757,4),4,288)
 sheet(name+'-end',pictures,CLOSE_HANDOFF,4,272)
 if name in ('final','public-share','preview'):
  sheet(name+'-file',pictures,FILE_HANDOFF,4,304)
  sheet(name+'-tips',pictures,TIP_HANDOFF,4,288)
 print(path.name,'decoded',expected,'low-motion spans',status['low_motion'],'widest',changes[:4],flush=True)
 return status
def native_bounds(im):
 h,w=im.shape[:2]
 bg=np.median(im[:40,:40],axis=(0,1))
 d=np.max(np.abs(im.astype(np.int16)-bg),axis=2)
 yy,xx=np.nonzero(d>25)
 if len(yy)<100:raise ValueError('Missing end mark')
 bounds=[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1]
 x0,y0,x1,y1=bounds
 dx=(x0+x1-w)*.5;dy=(y0+y1-h)*.5
 if max(abs(dx),abs(dy))>2:raise ArithmeticError((bounds,dx,dy))
 return dict(bounds=bounds,center_offset=[dx,dy],stock_bgr=bg.tolist())
def get_frames(path,frames,width=1920):
 ids=sorted(set(frames))
 expr='+'.join(f'eq(n\\,{i})' for i in ids)
 vf='select='+expr+','+fpfilter(width)
 return zip(ids,images(path,vf,width,width*9//16,len(ids)),strict=True)
def details(path,poster=False):
 variant=path.stem=='public-share'
 positions=json.loads((R/'details.json').read_text('utf-8'))
 shots=[] if variant else positions[:-1]
 shots+=[positions[-1]]
 ids=set([LOCK-1,LOCK,2630,2699,537,780,2424])
 for f,x,y in shots:ids.update(range(f-2,f+3))
 covers=[0,58,150,221,340,902,919,1408,1781,2013,2193,2221,2241]
 if poster:ids.update(covers)
 if not variant:ids.update(TIP_HANDOFF+FILE_HANDOFF)
 early={};strip={}
 cells=288;h=163
 result=np.full((len(shots)*(h+20),5*cells,3),38,np.uint8)
 marks={};end_samples={};options={}
 for f,im in get_frames(path,ids):
  if not variant:
   if f in TIP_HANDOFF:early[f]=im[365:717,632:1258].copy()
   if f in FILE_HANDOFF:
    strip[f]=cv.resize(im[126:954,224:1696],(480,270),interpolation=cv.INTER_AREA)
  if f==537:store(path.stem+'-prompt.jpg',im[429:657,320:1600],99)
  if f==780:store(path.stem+'-reply.jpg',cv.resize(im,(1232,693),interpolation=cv.INTER_AREA),97)
  if f==2424:store(path.stem+'-name.jpg',im[421:670,380:1540],99)
  if f in (LOCK-1,LOCK,2630,2699):
   marks[str(f)]=native_bounds(im)
   end_samples[f]=im[370:710,790:1130,:].copy()
  for i,(center,x,y) in enumerate(shots):
   v=f-center
   if abs(v)>2:continue
   top=max(0,min(1080-h,int(y)-h//2));left=max(0,min(1920-cells,int(x)-cells//2))
   dy=i*(h+20);dx=(2+v)*cells
   result[dy:dy+h,dx:dx+cells]=im[top:top+h,left:left+cells]
   cv.putText(result,str(f),(dx+5,dy+h+15),cv.FONT_HERSHEY_DUPLEX,.45,(239,241,247),1,cv.LINE_AA)
  if poster:
   if f==POSTER:cv.imwrite(str(R/'poster.jpg'),im,[cv.IMWRITE_JPEG_QUALITY,98])
   if f in covers:
    options[f]=cv.resize(im,(448,252),interpolation=cv.INTER_AREA)
    if f in (58,902,2221,2193):store('cover-%d.jpg'%f,im,98)
 if poster:sheet('cover-choices',options,covers,3,368)
 if early:sheet('tip-detail',early,TIP_HANDOFF,3,432)
 if strip:
  sheet('file-rise',strip,FILE_HANDOFF[:12],3,448)
  sheet('file-use',strip,FILE_HANDOFF[12:],3,448)
 store(path.stem+'-details.jpg',result,98)
 marks['end_delta']=round(float(np.abs(end_samples[2699].astype(np.int16)-end_samples[LOCK]).mean()),5)
 store(path.stem+'-mark.jpg',end_samples[2699],100)
 return marks
def sample_report(path,segment):
 guard.budget(R,10)
 rows=checkmeta(path,width=segment.width,expected=segment.frames,joined=False)
 rows['mix']=music_check(path)
 rows['images']=trace(path,segment.frames,segment.start)
 write_json(REVIEW/(path.stem+'-check.json'),rows)
def all_masters():
 import mix
 reports={}
 for name in ('final','public-share'):
  path=R/(name+'.mp4')
  guard.budget(R,10)
  print('Verifying',name,flush=True)
  stats=checkmeta(path)
  stats['mix']=music_check(path)
  stats['images']=trace(path)
  stats['identity']=details(path,poster=(name=='final'))
  reports[name]=stats
  write_json(REVIEW/(name+'-check.json'),stats)
 full,study=reports.values()
 for key in ('sps','pps'):
  assert full[key]==study[key],key
 assert full['mix']['aac_sha256']==study['mix']['aac_sha256']
 assert full['images']['common_rgb_hash']==study['images']['common_rgb_hash']
 assert full['bytes']<85*1024**2 and study['bytes']<85*1024**2
 for stats in reports.values():
  assert -15.01<=stats['mix']['input_i']<=-13.99 and stats['mix']['input_tp']<=-1.20
 score_events()
 hits=mix.measure()
 reports['sync']=dict(Counter(v['evidence'] for v in hits))
 reports['poster']=dict(frame=POSTER,sha256=filehash(R/'poster.jpg'),bytes=(R/'poster.jpg').stat().st_size)
 write_json(R/'verification.json',reports)
 print('Verified',[(k,v['bytes'],v['sha256']) for k,v in list(reports.items())[:2]],flush=True)
if __name__=='__main__':
 stage=sys.argv[1] if len(sys.argv)>1 else 'master'
 if stage=='proof':sample_report(R/'proof.mp4',TEST)
 elif stage=='preview':
  sample_report(R/'preview.mp4',CUT)
  sample_report(REVIEW/'public-close.mp4',CLOSE)
 elif stage=='master':all_masters()
 else:raise ValueError(stage)



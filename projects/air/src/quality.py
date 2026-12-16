"""Verify the cut, in the container and after decoding. Use no original RGB in the proof sheets."""
from common import *
from master import read,save,sha,clock,check_stream
from subprocess import Popen,PIPE,check_output
from fractions import Fraction
import platform
import notes,matches,audio,render,continuity
POSTER=94
POSTER_OPTIONS=[82,94,105,1093,1852,2028,2149,2166,2304,2434,2548,2678]
SHEET=[5,14,39,51,60,78,94,123,136,149,150,155,183,204,217,230,245,282,
        301,329,352,368,385,402,414,451,458,487,519,535,561,582,612,644,673,694,
        717,737,764,794,824,844,864,899,927,939,961,978,1001,1024,1046,1054,1083,1118,
        1134,1157,1199,1216,1247,1278,1311,1336,1369,1387,1421,1452,1478,1492,1510,1527,1544,1575,
        1605,1631,1664,1690,1720,1745,1772,1796,1802,1833,1859,1887,1912,1934,1966,1996,2017,2034,
        2050,2073,2098,2125,2153,2178,2225,2253,2303,2342,2368,2398,2418,2456,2496,2526,2571,2678]
def probe(path,*args):
 return json.loads(check_output(['ffprobe','-v','error',*args,'-of','json',str(path)]))
def config_hash(path):
 return probe(path,'-select_streams','v:0','-show_entries','stream=extradata_hash','-show_data_hash','sha256')['streams'][0]['extradata_hash']
def metadata(path):
 info=probe(path,'-show_streams','-show_format')
 assert len(info['streams'])==2
 video,sound=info['streams']
 check_stream(video,2700)
 def check(st,pairs):
  for key,val in pairs.items():
   if st.get(key)!=val:raise ValueError((key,st.get(key),val))
 check(video,dict(sample_aspect_ratio='1:1',pix_fmt='yuv420p',field_order='progressive',r_frame_rate='60/1',
      time_base='1/60000',start_pts=0,duration_ts=2700000,duration='45.000000'))
 check(sound,dict(codec_name='aac',channels=2,channel_layout='stereo',sample_rate='48000',
      time_base='1/48000',start_pts=0,duration_ts=2160000,duration='45.000000'))
 check(info['format'],dict(start_time='0.000000',duration='45.000000'))
 comment=info['format']['tags']['comment']
 assert all(x in comment for x in ('Ketsa.uk','by/4.0','freemusicarchive.org','synchronized'))
 with path.open('rb') as f:
  header=f.read(4*1024*1024)
  assert 0<header.find(b'moov')<header.find(b'mdat')
 packets=probe(path,'-select_streams','v','-show_entries','packet=pts,dts,duration,flags')['packets']
 assert len(packets)==2700
 pts=sorted(int(v['pts']) for v in packets)
 dts=[int(v['dts']) for v in packets]
 assert pts==list(range(0,2700000,1000))
 assert all(b-a==1000 for a,b in zip(dts,dts[1:]))
 assert all(int(v['duration'])==1000 for v in packets)
 audio_packets=probe(path,'-select_streams','a','-show_entries','packet=pts,duration:packet_side_data=side_data_type,skip_samples,discard_padding')['packets']
 assert all(int(a['pts'])+int(a['duration'])==int(b['pts']) for a,b in zip(audio_packets,audio_packets[1:]))
 skip=sum(int(side.get('skip_samples',0)) for side in audio_packets[0].get('side_data_list',[]))
 assert int(audio_packets[0]['pts'])+skip==0
 samples=int(audio_packets[-1]['pts'])+int(audio_packets[-1]['duration'])
 assert samples==2700*800
 return dict(video=video,audio=sound,comment=comment,faststart=True,
             packet_pts_ticks=[pts[0],pts[-1]],packet_dts_ticks=[dts[0],dts[-1]],step_ticks=1000,
             aac_priming_samples=skip,aac_packet_count=len(audio_packets),presented_stereo_samples=samples,
             keyframe_count=sum('K' in v['flags'] for v in packets))
def listening_copy(path,directory):
 """The master is stereo. These three short mono reductions are for internal playback."""
 signal=audio.slice48(path)[:45*48000]
 assert signal.shape==(2160000,2) and np.isfinite(signal).all()
 for i in range(3):
  audio.excerpt((directory.name+f'/listen-{i}'),signal[i*720000:(i+1)*720000])
 return dict(stereo_correlation=round(float(np.corrcoef(signal.T)[0,1]),5),
             first_5ms_peak_dbfs=round(audio.dbfs(signal[:240]),2),
             last_5ms_peak_dbfs=round(audio.dbfs(signal[-240:]),2))
def strips(directory,centers):
 out={}
 for f,x,y in centers:
  x0=max(0,min(1920-320,x-160));y0=max(0,min(1080-180,y-90))
  image=Image.new('RGB',(3*322+2,3*198+2),'#E8E9EB')
  out[f]=[image,ImageDraw.Draw(image),(x0,y0,x0+320,y0+180),x,y]
 return out
def inspect_part(path,tag,index,a,b):
 directory=proof/tag
 directory.mkdir(exist_ok=True)
 groups=[
 [0,12,39,51,66,79,94,116,124,145,149,150,151,154,161,184,212,220,
  222,225,230,232,235,245,281,307,329,353,358,375,383,399,407,411,428,451,
  454,459,460,469,470,484,511,521,536,544,550,561,565,566,571,583,600,607],
 [608,625,638,652,671,686,704,716,744,764,771,794,807,824,844,864,899,912,
  928,933,939,946,956,961,968,990,1004,1013,1024,1034,1046,1054,1083,1118,1137,1199],
 [1201,1216,1256,1262,1311,1344,1355,1363,1367,1378,1387,1418,1442,1468,1510,1515,1519,1527,
  1537,1549,1558,1575,1598,1605,1631,1664,1690,1720,1745,1772,1796,1802,1833,1859,1887,1912,
  1934,1966,1996,2017,2034,2035,2073,2125,2153,2225,2303,2368,2398,2418,2456,2496,2545,2678]]
 frames=groups[index-1]
 assert all(a<=f<b for f in frames)
 expr='+'.join(f'eq(n\\,{f-a})' for f in frames)
 vf='select='+expr+',scale=in_range=tv:out_range=full:in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=rgb24'
 size=1920*1080*3
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-xerror','-threads','2','-i',str(path),
  '-map','0:v:0','-an','-filter_threads','2','-vf',vf,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
 job=Popen(cmd,stdout=PIPE,bufsize=2*size)
 selected={94,149,150,232,383,451,625,652,844,939,961,1034,1054,1199,1367,1510,1527,1631,1833,2034,2035,2153,2303,2545}
 sheet=[]
 try:
  for j,f in enumerate(frames):
   raw=job.stdout.read(size)
   if len(raw)!=size:raise ValueError((f,len(raw),size))
   rgb=np.frombuffer(raw,'u1').reshape(1080,1920,3)
   if f in selected:Image.fromarray(rgb).save(directory/f'frame-{f:04d}.jpg',quality=97,subsampling=0)
   sheet.append((f,Image.fromarray(cv.resize(rgb,(510,287),interpolation=cv.INTER_AREA))))
   if len(sheet)==18:
    render.assemble(sheet,directory/f'part-{index}-{j//18}.jpg',498,3)
    sheet=[]
  assert not job.stdout.read(1)
 finally:
  job.stdout.close()
  code=job.wait()
 if code:raise ValueError(('decode',code))
 print('Decoded check plates',index,len(frames),flush=True)
def video_scan(path,directory):
 guard.budget(proj)
 centers=notes.points()
 sheets=strips(directory,centers)
 seams=(150,460,470,522,550,600,659,712,908,1013,1137,1200,1256,1355,1442,1672,1796,2035,2514,2545)
 frames={t+d for t in seams for d in (-2,-1,0,1)}
 sequence=[]
 starts={j for group in notes.directors_pass()['shot_starts'] for j in group['frames']}
 last=None;temporal=[];see=[];poster=[]
 vf='scale=in_range=tv:out_range=full:in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=rgb24'
 size=1920*1080*3
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-xerror','-err_detect','explode','-threads','2','-i',str(path),
  '-map','0:v:0','-an','-filter_threads','2','-vf',vf,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-']
 job=Popen(cmd,stdout=PIPE,bufsize=2*size)
 assert job.stdout is not None
 try:
  f=0;number=1
  while True:
   raw=job.stdout.read(size)
   if not raw:break
   if len(raw)!=size:raise ValueError((f,len(raw),size))
   rgb=np.frombuffer(raw,'u1').reshape(1080,1920,3)
   if f in frames:
    sequence.append((f,Image.fromarray(cv.resize(rgb,(360,203),interpolation=cv.INTER_AREA))))
    if len(sequence)==20:
     render.assemble(sequence,directory/f'joins-{seams.index(f-1)//5+1}.jpg',360,4)
     sequence=[]
   if f in SHEET:
    see.append((f,Image.fromarray(cv.resize(rgb,(510,287),interpolation=cv.INTER_AREA))))
    if len(see)==18:
     render.assemble(see,directory/f'screen-{number}.jpg',498,3)
     number+=1;see=[]
   if f in POSTER_OPTIONS:
    poster.append((f,Image.fromarray(cv.resize(rgb,(550,309),interpolation=cv.INTER_AREA))))
    if f==POSTER:Image.fromarray(rgb).save(directory/'poster.jpg',quality=97,subsampling=0)
   for center,(image,draw,box,_,_) in sheets.items():
    i=f-center+4
    if 0<=i<=8:
     x=2+(i%3)*322;y=2+(i//3)*198
     image.paste(Image.fromarray(rgb[box[1]:box[3],box[0]:box[2]]),(x,y))
     draw.text((x+3,y+181),f'{f:04d}    {f/60:05.2f}',fill='#252928')
     if i==8:image.save(directory/f'motion-{center:04d}.jpg',quality=97,subsampling=0)
   mean=cv.mean(rgb)[:3]
   luma=(.2126*mean[0]+.7152*mean[1]+.0722*mean[2])/255.
   d=0. if last is None else sum(cv.mean(cv.absdiff(last,rgb))[:3])/3.
   temporal.append((f,round(luma,7),round(d,8)))
   if f%240==0:print('Decoded frame',f,guard.report(proj),flush=True)
   last=rgb
   f+=1
 finally:
  job.stdout.close()
  code=job.wait()
 if code or f!=2700:raise ValueError((code,f))
 if see:render.assemble(see,directory/f'screen-{number}.jpg',498,3)
 render.assemble(poster,directory/'poster-options.jpg',526,3)
 rows=sorted((x for x in temporal if x[0]),key=lambda row:row[2])
 jumps=[]
 for i in range(5,len(temporal)-5):
  if i in starts:continue
  neighbours=[temporal[j][2] for j in range(i-4,i+5) if j!=i and j not in starts]
  mid=sorted(neighbours)[len(neighbours)//2]
  current=temporal[i][2]
  # Report unusually abrupt image changes even when they are intentional UI events.
  if current>=max(1.05,3.35*mid):jumps.append((i,round(current,3),round(mid,3)))
 save(directory/'continuity.json',dict(fields=['frame','mean_abs_rgb_change_0_to_255','local_median'],rows=jumps))
 save(directory/'decoded-deltas.json',dict(fields=['frame','mean_bt709_luma_0_to_1','mean_abs_rgb_change_0_to_255'],rows=temporal))
 return dict(frames=f,decoded_posters=POSTER_OPTIONS,poster=POSTER,strip_centers=centers,
             exact_repeats=[r[0] for r in rows if r[2]==0],least_motion=rows[:10],
             largest_changes=list(reversed(rows[-12:])),mean_luma_min_max=[min(y[1] for y in rows),max(y[1] for y in rows)])
def verify(path,tag,recipe=None):
 directory=proof/tag
 directory.mkdir(exist_ok=True)
 info=metadata(path)
 configs={path.name:config_hash(path)}
 if recipe:
  configs.update({r['file']:config_hash(output/r['file']) for r in recipe['parts']})
 info.update(h264_extradata=configs,config_identical=len(set(configs.values()))==1,strict_decode='-xerror -err_detect explode')
 print('H.264 configuration',configs,flush=True)
 info.update(listening_copy(path,directory))
 save(directory/'edit-continuity.json',continuity.check())
 loud,true=audio.meter(path)
 print('AAC loudness',loud,'LUFS,',true,'dBTP',flush=True)
 if not (-15.0<=loud<=-14.0 and true<=-1.2):raise ValueError((loud,true))
 hit=matches.run(path,directory/'matches.json')
 status={k:sum(r['evidence']==k for r in hit) for k in ('match','weak','ambiguous')}
 outside=[r for r in hit if r['evidence']=='match' and abs(r['delay_ms'])>1000./60]
 print('Direct source evidence',status,'Review',outside,flush=True)
 extra='matches-with-music-removed.json'
 matches.secondary(path,directory/extra,hit)
 scan=video_scan(path,directory)
 print('Decoded RGB repeats',scan['exact_repeats'],flush=True)
 info.update(integrated_lufs=loud,true_peak_dbtp=true,audio_matches=status,correlation_review=outside,
    supplemental_music_subtraction_test=(directory/extra).relative_to(proj).as_posix(),matches_sha256=sha(directory/'matches.json'),
    bytes=path.stat().st_size,sha256=sha(path),poster_sha256=sha(directory/'poster.jpg'),
    decode=scan,verified_utc=clock(),render=recipe,
    python=platform.python_version(),ffmpeg=check_output(['ffmpeg','-version']).decode(errors='replace').splitlines()[0])
 save(directory/'verification.json',info)
 save(directory/'points.json',scan['strip_centers'])
 save(directory/'director.json',notes.directors_pass())
 notes.array(proj/'sources.json',notes.sources())
 notes.array(proj/'cues.json',notes.events())
 print('Verified',path.name,info['sha256'],info['bytes'],'bytes',flush=True)
 return directory
if __name__=='__main__':
 verify(proj/'final.mp4','recheck')


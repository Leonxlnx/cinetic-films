"""Independent decode and frame review of the muxed program.

One strict read emits a compact luma survey, a decoded frame fingerprint and readable contact boards.
A second selected read converts the native requested frames back from Rec.709 for optical inspection.
"""
from render import guard,proj,CUTS,probe,exact,jsonfile,digest,sp,Path,sys,json,FPS,N,AUDIO,version
import os,math,re,time,collections
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
BASE=['ffmpeg','-hide_banner','-v','error','-y','-threads','2','-filter_threads','1','-err_detect','explode','-xerror','-nostdin']
OUT=proj/'proof'
MOBILE=320
FONT=proj/'assets'/'Inter.ttf'
SAMPLES=json.loads((proj/'edit.json').read_text(encoding='utf-8-sig'))
DETAILS=json.loads((proj/'details.json').read_text(encoding='utf-8-sig'))
CUES=json.loads((proj/'cues.json').read_text(encoding='utf-8-sig'))
def packets(path,kind):
 args=['ffprobe','-v','error','-select_streams',kind+':0','-show_packets',
  '-show_entries','packet=pts,dts,duration,flags,side_data_list','-of','json',str(path)]
 return json.loads(sp.check_output(args))['packets']
def timeline(c):
 v=exact(c.dest,c,c.count)
 doc=probe(c.dest)
 assert len(doc['streams'])==2
 assert v['chroma_location']=='left'
 assert v['codec_tag_string']=='avc1'
 assert v['start_pts']==0
 a=doc['streams'][1]
 assert a['codec_type']=='audio' and a['codec_name']=='aac' and a['profile']=='LC'
 assert int(a['sample_rate'])==48000 and a['channels']==2 and a['channel_layout']=='stereo'
 assert int(a['duration_ts'])==c.count*800 and a['start_pts']==0
 assert int(a['bit_rate'])>=220000 and int(a['bit_rate'])<=290000
 assert float(doc['format']['duration'])==c.duration
 title=doc['format']['tags']['title']
 comment=doc['format']['tags']['comment']
 assert not any(token in str(doc['format']['tags']).lower() for token in ['users/','users\\','workspace','codex','.venv'])
 assert comment.strip()==(proj/'public.txt').read_text(encoding='utf-8-sig').strip()
 with c.dest.open('rb') as file:
  header=file.read(2*1024*1024)
 moov,mdat=header.index(b'moov'),header.index(b'mdat')
 assert 0<moov<mdat
 tagged=header[moov:mdat].find(b'colrnclx\x00\x01\x00\x01\x00\x01\x00')>=0
 assert tagged,'Missing MP4 nclx 1,1,1 limited'
 outer=packets(c.dest,'v')
 pts=sorted(int(p['pts']) for p in outer)
 dts=[int(p['dts']) for p in outer]
 assert len(outer)==c.count and pts==[k*1000 for k in range(c.count)]
 assert all(int(p['duration'])==1000 for p in outer)
 assert all(j-i==1000 for i,j in zip(dts,dts[1:]))
 keys=sorted(int(p['pts'])//1000+c.start for p in outer if 'K' in p['flags'])
 for lo,hi in c.chapters:assert lo in keys,(lo,keys)
 packet_audio=packets(c.dest,'a')
 end=packet_audio[-1]
 assert end['pts']+end['duration']==c.count*800
 start=packet_audio[0]
 if start['pts']<0:
  assert int(start['side_data_list'][0]['skip_samples'])==-start['pts']
 for p,q in zip(packet_audio,packet_audio[1:]):assert p['pts']+p['duration']==q['pts']
 # Independently inspect the stream's H.264 VUI, separate from the MP4 color atom.
 args=['ffmpeg','-nostdin','-hide_banner','-v','verbose','-threads','1','-i',str(c.dest),
   '-map','0:v:0','-c:v','copy','-frames:v','1','-bsf:v','trace_headers','-f','null','-']
 run=sp.run(args,stdout=sp.PIPE,stderr=sp.PIPE,check=True)
 log=run.stderr.decode('utf-8','replace')
 vui={}
 for name,value in [('frame_mbs_only_flag',1),('colour_primaries',1),('transfer_characteristics',1),
  ('matrix_coefficients',1),('video_full_range_flag',0),('aspect_ratio_idc',1)]:
  found=re.search(r'\b'+name+r'\b[^\r\n]*?=\s*(\d+)',log)
  if not found:raise ValueError(('SPS field missing',name,log[-210:]))
  actual=int(found[1]);assert actual==value,(name,value,actual)
  vui[name]=actual
 return dict(file=c.dest.name,seconds=c.duration,count=c.count,width=c.width,height=c.height,
  format='H.264 High progressive, square-pixel 4:2:0 Rec.709 limited',
  hash=digest(c.dest),bytes=c.dest.stat().st_size,fps='60/1',title=title,video_bps=int(v['bit_rate']),
  audio_bps=int(a['bit_rate']),aac='LC stereo 48 kHz',audio_duration_samples=a['duration_ts'],
  faststart_moov_offset=moov,first_mdat_offset=mdat,mp4_colr='nclx 1,1,1 limited',h264_sps=vui,
  avcc=v['extradata_hash'],keys=keys,video_pts_start=min(pts),audio_pts_start=a['start_pts'],
  compensated_aac_delay=-min(0,int(start['pts'])),pts_step='1000/60000',strictly_monotonic_dts=True,
  all_chapters_seekable=True)

def intervals(values,base=0,mincount=1):
 seen=[];lo=None
 for i,on in enumerate(list(values)+[False]):
  if on and lo is None:lo=i
  if not on and lo is not None:
   if i-lo>=mincount:seen.append([base+lo,base+i])
   lo=None
 return seen
def mini(c):
 """Output a frame hash for every native video frame, with a matching gray diagnostic preview."""
 path=OUT/(c.name+'-native.md5')
 w,h=MOBILE,MOBILE*9//16
 filters=f'[0:v:0]split=2[full][a];[a]scale={w}:{h}:flags=area,format=gray[mini]'
 cmd=BASE+['-i',str(c.dest),'-filter_complex_threads','1','-filter_complex',filters,
   '-map','[full]','-fps_mode','passthrough','-threads:v','1','-f','framemd5',str(path),
   '-map','[mini]','-threads:v','1','-fps_mode','passthrough','-f','rawvideo','-',
   '-map','0:a:0','-f','null',os.devnull]
 measures=[];gate_changes=[];prev=None;bright=None
 signatures=[]
 with sp.Popen(cmd,stdout=sp.PIPE,bufsize=2**20) as p:
  for f in range(c.start,c.stop):
   if (f-c.start)%180==0:guard.budget(proj,10)
   data=p.stdout.read(w*h)
   if len(data)!=w*h:raise EOFError((f,len(data),w*h))
   tile=np.frombuffer(data,'u1').reshape(h,w)
   if prev is None:prev=tile
   diff=cv2.absdiff(tile,prev)
   avg=float(tile.mean());motion=float(diff.mean())
   a=int((diff>28).sum())
   changes=(round(avg,3),round(motion,4),int(diff.max()),round(a/(w*h),4))
   measures.append(changes)
   if f>=2586:signatures.append(tile.copy())
   if avg<=1.:raise ValueError(('unexpected near-zero picture',f))
   prev=tile
  if p.stdout.read(1):raise ValueError('Extra frame')
  res=p.wait()
  if res:raise RuntimeError(('decode',res))
 rows=[line.rsplit(',',1)[-1].strip() for line in path.read_text(encoding='ascii').splitlines() if not line.startswith('#') and line]
 assert len(rows)==len(measures)==c.count
 data=np.array(measures)
 repeats=np.array([a==b for a,b in zip(rows,rows[1:])])
 hold=intervals(repeats,c.start+1,2)
 duplicate_intervals=[[l-1,r] for l,r in hold]
 visual_rest=intervals(data[:,1]<.027,c.start,13)
 opposed=[]
 for f in range(1,len(data)-1):
  a,b=data[f-1:f+1,0];d=data[f+1,0]
  if max(a,d)<b-6. or min(a,d)>b+6.:opposed.append(c.start+f)
 large=sorted([[int(k+c.start),round(float(data[k,1]),2)] for k in np.argpartition(data[:,1],-9)[-9:]],key=lambda z:-z[1])
 stats={'decoded':len(rows),'unique_decoded_md5':len(set(rows)),'exact_duplicate_pairs':int(repeats.sum()),
   'holds_of_three_or_more_frames':duplicate_intervals,'very_low_motion':visual_rest,'largest_luma_changes':large,
   'rapid_opposed_global_luma_spikes':opposed,'mean_luma_min':round(float(data[:,0].min()),1),
   'mean_luma_max':round(float(data[:,0].max()),1)}
 if signatures:
  board=np.stack(signatures)
  s=board.astype(np.int16)-board[-1].astype(np.int16)
  stats.update(final_settled_frames=len(board),hold_gray_peak_error=int(abs(s).max()),
   hold_gray_mean_error=round(float(abs(s).mean()),5),end_distinct_md5=len(set(rows[-len(board):])))
 (OUT/(c.name+'-luma.tsv')).write_text('frame\tmean\tmean_delta\tpeak_delta\tchanged_over_28\n'+
  ''.join(f'{c.start+i}\t'+ '\t'.join(map(str,row))+'\n' for i,row in enumerate(measures)),encoding='ascii')
 return stats

def chosen(c,frames):
 """Recover individual pictures by presentation index, from the exact program a viewer receives."""
 frames=sorted(set(f for f in frames if c.start<=f<c.stop))
 if not frames:return
 filt="select='"+'+'.join('eq(n,'+str(f-c.start)+')' for f in frames)+"'"
 filt+=',scale=in_range=tv:out_range=full:in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=rgb24'
 args=BASE+['-i',str(c.dest),'-map','0:v:0','-an','-vf',filt,'-threads:v','1','-fps_mode','passthrough',
  '-pix_fmt','rgb24','-f','rawvideo','pipe:1']
 size=c.width*c.height*3
 with sp.Popen(args,stdout=sp.PIPE,bufsize=2**20) as p:
  for j,f in enumerate(frames):
   if j%19==0:guard.budget(proj,10)
   data=p.stdout.read(size)
   if len(data)!=size:raise EOFError(('selected',f,len(data)))
   yield f,np.frombuffer(data,'u1').reshape(c.height,c.width,3)
  if p.stdout.read(1):raise RuntimeError('Unexpected extra output')
  if p.wait():raise RuntimeError('Frame extraction')
class Board:
 def __init__(self,frames,w,h,cols):
  self.frames=list(frames)
  self.cols=cols;self.w=w;self.h=h
  self.pic=Image.new('RGB',(cols*(w+5)+5,((len(self.frames)+cols-1)//cols)*(h+28)+5),(38,40,47))
  self.draw=ImageDraw.Draw(self.pic)
  self.font=ImageFont.truetype(str(FONT),13)
 def put(self,f,image,tag=''):
  if f not in self.frames:return
  idx=self.frames.index(f)
  x=5+(idx%self.cols)*(self.w+5)
  y=5+(idx//self.cols)*(self.h+28)
  self.pic.paste(Image.fromarray(cv2.resize(image,(self.w,self.h),interpolation=cv2.INTER_AREA)),(x,y))
  self.draw.text((x+4,y+self.h+3),f'{f:04d}      {f/60.:.2f}s    '+tag,font=self.font,fill='#DCE1FF')
 def save(self,name,ext='jpg'):
  self.pic.save(OUT/(name+'.'+ext),quality=95,subsampling=0)
def intervals_book(index,cols=4,w=368):
 h=round(w*9/16)
 return [Board(index[k:k+20],w,h,cols) for k in range(0,len(index),20)]

# Decoded gesture studies in the same verification pass, so a difficult opening does not require
# a new render just to see its color handoff every two or three frames.
GESTURES={
 'duet':[340,345,350,354,358,362,367,372,376,380,383,385,387,389,391,395,398,405,410,414],
 'decision':[417,421,425,429,433,436,439,441,443,444,446,449,452,455,458,462,466,470,478,496],
 'three':[0,5,10,14,17,19,22,25,28,31,34,36,39,42,45,47,50,53,59,64],
 'same':[78,81,83,85,87,89,91,93,95,96,97,98,100,103,106,108],
 'once':[159,164,168,173,179,184,188,190,192,194,197,200,204,208,212,218,222,226,230,238],
 'triage':[302,312,319,324,331,337,344,351,358,368,439,454,465,476,488,508,518,524,532,544],
 'issue':[650,656,663,670,677,684,688,692,695,698,703,707,711,714,718,723,728,732,744,754],
 'branch':[1193,1198,1205,1211,1216,1223,1228,1236,1244,1251,1258,1263,1267,1272,1278,1285,1294,1305,1315,1325],
 'switch':[1412,1417,1418,1419,1420,1423,1430,1438,1452,1461,1467,1471,1477,1486,1495,1504,1522,1549,1554,1564],
 'reopen':[2052,2058,2065,2071,2076,2081,2087,2091,2094,2097,2101,2104,2108,2114,2123,2135,2141,2148,2155,2165],
 'reply':[2357,2358,2360,2362,2364,2366,2368,2369,2370,2371,2372,2375,2383,2392,2401,2410,2417,2424,2426,2432],
 'end':[2506,2514,2520,2526,2530,2534,2538,2542,2546,2550,2551,2553,2556,2560,2566,2573,2580,2586,2616,2699]}
def picture_book(c,poster=None):
 import palette
 edits=[r['sample'] for r in SAMPLES if c.start<=r['sample']<c.stop]
 frames=set(edits)
 frames.update(f for f in palette.PICKS if c.start<=f<c.stop)
 checks=[]
 reads=sorted(set(f for x in SAMPLES if 'line' in x for f in (x['readable'],x['read_until']-1) if c.start<=f<c.stop))
 frames.update(reads)
 shots={f:(x,y) for f,x,y in DETAILS if c.start<=f<c.stop}
 frames.update(shots)
 contacts=sorted(set(x['frame'] for x in CUES if c.start<=x['frame']<c.stop))
 frames.update(contacts)
 index={'beats':intervals_book(edits),'read':intervals_book(reads),'contact':intervals_book(contacts)}
 for name,group in GESTURES.items():
  if c.name=='preview' or (c.name=='master' and name in ('duet','decision')):
   frames.update(group)
   index['move-'+name]=intervals_book(group,4,336)
 h=196 if c.width==1920 else 158;w=366 if c.width==1920 else 316
 details=Board(shots,w,h,4)
 if c.stop==N:frames.update([2586,2643,2699])
 if poster is not None:
  assert c.width==1920 and c.dest.name=='final.mp4' and c.start<=poster<c.stop
  frames.add(poster)
 seal={};end={};poster_stats={}
 for f,pixels in chosen(c,frames):
  if f in palette.PICKS:checks.extend(palette.evaluate(f,pixels))
  for pages in index.values():
   for page in pages:page.put(f,pixels)
  if f in shots:
   x,y=shots[f]
   l=max(0,min(c.width-w,round(x*c.width/1920)-w//2))
   t=max(0,min(c.height-h,round(y*c.height/1080)-h//2))
   details.put(f,pixels[t:t+h,l:l+w],f'{x}, {y}')
  if f in [2586,2643,2699]:
   end[f]=pixels.copy()
   yy,xx=np.where(pixels[:,:,1]>125)
   edges=map(int,(xx.min(),yy.min(),xx.max(),yy.max()))
   left,top,right,bottom=edges
   seal[f]=dict(bounds=[left,top,right,bottom],offset=[(left+right+1-c.width)*.5,(top+bottom+1-c.height)*.5])
  if f==poster:
   dest=proj/'poster.jpg'
   Image.fromarray(pixels).save(dest,quality=97,subsampling=0,optimize=True)
   poster_stats={'frame':poster,'sha256':digest(dest),'bytes':dest.stat().st_size}
 for name,group in index.items():
  for j,page in enumerate(group):page.save(f'{c.name}-{name}-{j+1}','png' if name.startswith('move-') else 'jpg')
 details.save(c.name+'-detail','png')
 if end:
  seam=cv2.absdiff(end[2586],end[2699])
  seal['first_last_rgb_delta']={'mean':round(float(seam.mean()),6),'max':int(seam.max()),'pixels_over_4':int(np.sum(np.max(seam,axis=2)>4))}
 return dict(signature=seal,poster=poster_stats,palette_checks=checks)

def sound(c):
 # Re-measure from decoded video audio. Direct evidence uses the original, unaltered 85 ms search.
 from score import read_mix,aac_report,events,inspect,decode,S
 if c.count<N:
  y=decode(c.dest,S,True)
  return dict(excerpt=inspect(y[:c.count*800]))
 y=read_mix(c.dest)
 if len(y)!=S*45:raise ValueError('Audio sample count')
 raw=read_mix(AUDIO)
 if not np.array_equal(raw,y):raise RuntimeError('Audio differs from approved score')
 hits,meter=aac_report(y,events('concert'))
 assert len(hits)==len(CUES)
 for hit,row in zip(hits,CUES):assert hit['frame']==row['frame'] and hit['action']==row['action']
 histogram=dict(collections.Counter(r['evidence'] for r in hits))
 assert -15<=meter['integrated']<=-14. and meter['true_peak']<=-1.2
 meter.update(matches=histogram,worst_ms=max(abs(v['delay_ms']) for v in hits),weakest=min(v['correlation'] for v in hits),
  same_pcm_as_score=True)
 where=proj/'matches.json' if c.name=='master' else OUT/(c.name+'-matches.json')
 jsonfile(where,hits)
 return meter

def proof(c,poster=None):
 guard.budget(proj,10)
 recap=timeline(c)
 print('timeline',json.dumps(recap,ensure_ascii=True),flush=True)
 guard.budget(proj,10)
 recap['picture']=mini(c)
 print('picture',json.dumps(recap['picture']),flush=True)
 guard.budget(proj,10)
 recap.update(picture_book(c,poster))
 print('signature',json.dumps(recap['signature']),flush=True)
 print('interior RGB medians',[(c['swatch'],c['max_channel_delta']) for c in recap['palette_checks']],flush=True)
 guard.budget(proj,10)
 recap['meter']=sound(c)
 print('audio',json.dumps(recap['meter']),flush=True)
 jsonfile(proj/'output'/(c.name+'-verified.json'),recap)
 return recap
def extra(c,name,frames,width=420,columns=4):
 board=Board(frames,width,round(width*9/16),columns)
 for f,pix in chosen(c,frames):board.put(f,pix)
 board.save(name,'png')
if __name__=='__main__':
 guard.budget(proj,10)
 selected=CUTS[sys.argv[1]]
 if len(sys.argv)>2 and sys.argv[2]=='extra':
  extra(selected,sys.argv[3],[int(n) for n in sys.argv[4].split(',')])
 else:proof(selected,int(sys.argv[2]) if len(sys.argv)>2 else None)

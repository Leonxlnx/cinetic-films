"""Measure whether a freshly encoded signature remains absolutely still."""
from verify import *
from sensor import Sensor

def for_lock(fmt,n,out,mode):
 cmd=arguments(fmt,n,out)
 if mode=='normal':return cmd
 i=cmd.index('-x264-params')+1
 cmd[i]+=':scenecut=0'
 if mode=='zone':cmd[i]+=f':zones=0,{n-1},q=12'
 if mode=='unweighted':cmd[i]+=':aq-mode=0:mbtree=0'
 if mode=='constant':
  j=cmd.index('-crf')
  cmd[j:j+2]=['-qp','13']
 if mode=='capped':cmd[i]+=':qpmin=12:qpmax=12'
 cmd[-1:-1]=['-force_key_frames','expr:gte(t,0)','-forced-idr','1']
 return cmd

def check(n=41):
 assert in_gate()
 fmt=FORMATS['final']
 folder=CACHE/'lock'
 folder.mkdir(exist_ok=True,parents=True)
 eye=Sensor(fmt.width)
 data=eye.read(2603,opaque=True)
 results=[];base=None
 for tag in ['normal','forced','zone','unweighted','constant','capped']:
  out=folder/f'{tag}.mp4'
  cmd=for_lock(fmt,n,out,tag)
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  try:
   for _ in range(n):assert proc.stdin.write(memoryview(data))==data.nbytes
   proc.stdin.close();assert proc.wait()==0
  except BaseException:
   proc.terminate();proc.wait();raise
  codec_hash=shape_check(out,fmt,n)
  if base is None:base=codec_hash
  values=decode_checksums(out)
  packets=packet_info(out)
  info=dict(mode=tag,frames=len(values),variants=len(set(values)),match=codec_hash==base,
   extradata_hash=codec_hash,first_dts=packets[0]['dts'],keys=sum('K' in p['flags'] for p in packets),
   kbps=round(out.stat().st_size*8*60/n/1000),
   max_packet=max(int(p['size']) for p in packets))
  print(info,flush=True)
  results.append(info)
  guard.budget(ROOT,10)
  if info['variants']==1 and info['match'] and info['first_dts']==results[0]['first_dts'] and info['kbps']<13800:break
 put(EVIDENCE/'signature-test.json',results)
if __name__=='__main__':check(97)

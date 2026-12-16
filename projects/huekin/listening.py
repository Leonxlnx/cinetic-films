"""Inspect the decoded program, mono fold, delivery gain and matched contacts."""
from audio import *
sys.path.insert(0,str(ROOT.parent.parent/'cinetic-studio'/'scripts'))
from stage import find_hit
TAKES=DIR/'takes'

def put(file,payload):
 file.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def pick(file):return json.loads(Path(file).read_text(encoding='utf8'))
def read_program(path,offset=0.,length=45.):
 args=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1','-i',str(path),'-map','0:a:0','-ss',str(offset),'-t',str(length),'-ac','2','-ar',str(RATE),'-f','f32le','-']
 return np.frombuffer(subprocess.check_output(args),dtype='float32').reshape(-1,2)
def meters(path):
 args=['ffmpeg','-hide_banner','-nostats','-threads','1','-filter_threads','1','-v','info','-i',str(path),'-vn','-sn','-map','0:a:0','-af','loudnorm=I=-14.5:LRA=11:TP=-1.4:print_format=json','-f','null','-']
 t=subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,errors='ignore').stderr
 j=json.loads(t[t.rindex('{'):t.rindex('}')+1])
 return {k[6:]:float(v) for k,v in j.items() if k.startswith('input_')}
def meter_points(program=None,first=0):
 p=program if program is not None else read_program(DIR/'mix.m4a')
 y=mono(p)
 def db(a):return round(float(dbv(a)),3)
 def stats(x):
  return dict(peak=db(peak(x)),rms=db(RMS(x)),mean=db(np.mean(x)))
 def scene(a,b):
  l,r=p[a:b].T
  return dict(stereo=stats(p[a:b]),fold=stats(y[a:b]),lr=round(float(np.corrcoef(l,r)[0,1]),4))
 out={'all':scene(0,len(p)),'head':scene(0,clock(.15)),'end':scene(-clock(.25),len(p))}
 for i in [8,24,40,56,72,92]:
  k=clock(i*B)-first*FRAME
  if 1440<=k<len(p)-3840:out[str(i)]=scene(k-1440,k+3840)
 return out
def contacts(path,tag,base=None,first=0):
 markers=pick(DIR/'take_samples.json')
 program=read_program(path,length=45. if base is None else base/60)
 if base is not None:assert abs(len(program)-base*FRAME)<=1,(len(program),base)
 result=[];mono_data=stereo(mono(program));fold=[]
 for row0 in markers:
  v=row0['frame']
  action=row0['action']
  pos=(v-first)/60
  if pos<.02 or pos>duration(program)-.03:continue
  snd,fs=sf.read(TAKES/f'{v:04d}.wav',dtype='float32')
  assert fs==RATE and snd.shape[1]==2
  hit=row0['hit']/RATE
  out=find_hit(program,snd,pos,hit)
  mono_result=find_hit(mono_data,stereo(mono(snd)),pos,hit)
  result.append(dict(frame=v,action=action,**out))
  fold.append(dict(frame=v,action=action,**mono_result))
  print(f"{v:4d}  {out['evidence']:>9} {out['delay_ms']:7.2f} ms  {out['correlation']:.3f}   fold {mono_result['evidence']:>9} {mono_result['delay_ms']:7.2f} {mono_result['correlation']:.3f}")
 levels=meter_points(program,first)
 for name,data in [('sync',result),('mono-sync',fold),('meters',levels)]:put(DIR/f'{tag}-{name}.json',data)
 print('contacts',len(result),'clear',sum(r['evidence']=='match' for r in result),'mono',sum(r['evidence']=='match' for r in fold))
 print('whole',levels['all'])
 return result
if __name__=='__main__':
 path=ROOT/sys.argv[1]
 hits=contacts(path,path.stem)
 if path.name=='final.mp4':put(ROOT/'matches.json',hits)
 print('decoded',meters(path))

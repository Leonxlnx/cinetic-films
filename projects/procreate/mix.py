"""Windward | editable music, foley, speaker checks and mix. Export through the workstation gate."""
from take import *
sys.path.insert(0,str(D.parents[1]/'cinetic-studio/scripts'))
import stage
import hashlib
pi=math.pi
R=D/'review'
ALIGN=SR//F
def writejson(file,obj):file.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def program_parts():
 guard.budget(D,10)
 cues=mouthful()
 assert [c.frame for c in cues]==sorted(set(c.frame for c in cues))
 aux=np.zeros((T*SR,2),np.float32)
 parts=[]
 for contact in cues:
  y,hit=contact.play()
  at=contact.frame*ALIGN-hit
  # Begin from digital silence even where the bristles make contact on frame zero.
  if at<0:
   y=y[-at:].copy();hit+=at;at=0
   edge(y,.006,0.)
  l=max(0,at);r=min(len(aux),at+len(y))
  aux[l:r]+=y[l-at:r-at]
  parts.append((contact,y,hit))
 return aux,parts
def thematic():
 raw=bed('turn')
 # A gentle move into the first kit entrance and the last phrase. Preserve the recorded decays.
 shape=np.array([[0,.35],[4.0,.35],[5.1,.0],[8.6,0.],[11.3,-.25],[16.8,-.25],[17.31,.0],
                 [20.4,0],[21.21,-.31],[22.75,-.1],[24.9,-.35],[26.0,-.4],[29.24,-.01],
                 [30.61,-.3],[31.68,.22],[34.66,.22],[35.73,0.],[38.33,-.1],[40.67,.17],[41.81,.24],
                 [42.79,.0],[43.99,.23],[45.,.23]])
 bias=np.interp(np.arange(len(raw),dtype='f')/SR,shape[:,0],shape[:,1]).astype('f')
 raw*=db(bias[:,None])
 raw*=db(-15.53-pyln.Meter(SR).integrated_loudness(raw))
 return raw
def pocket(y,mult=1):
 # Small spaces for the first touch, the graphite, a tug of fabric and the two large splashes.
 gain=np.zeros(len(y),'f')
 for f,span,rise,hold,fall,amount in [
  (2,1,.05,.22,.21,.65),(132,1,.081,.43,.33,.94),(345,1,.06,.17,.27,.54),
  (745,1,.08,.23,.33,.28),(943,1,.052,.11,.21,.41),(1070,1,.08,.08,.17,.33),
  (1315,1,.104,.18,.32,1.43),(1675,1,.078,.09,.19,.54),(1740,1,.08,.15,.25,.49),
  (1825,1,.19,.3,.44,1.21),(2173,1,.06,.19,.26,.61),
  (2371,1,.082,.07,.27,.54),(2430,1,.119,.23,.26,.77)
 ]:
  t=f*ALIGN
  a,b,c=t-sample(rise),t+sample(hold),t+sample(hold+fall)
  l=max(0,a);r=min(len(y),c)
  ix=np.arange(l,r)
  curve=np.where(ix<t,(ix-a)/(t-a),np.where(ix<b,1.,(c-ix)/(c-b)))
  gain[l:r]-=np.sin(curve*(pi*.5))**2*amount*mult
 return y*db(gain[:,None])
def compressed(y,cap=-2.43):
 # Oversampled estimate with a shared stereo lookahead. A small reduction at attacks leaves the room intact.
 n=len(y)
 top=np.zeros(n,dtype='f')
 for k in range(2):
  z=signal.resample_poly(y[:,k],4,1)
  top=np.maximum(top,np.max(np.abs(z.reshape((-1,4))),axis=1))
 guard.budget(D,10)
 v=ndimage.maximum_filter1d(top,size=391,origin=-77)
 ratio=np.maximum(0,20*np.log10(1.e-6+v)-cap)
 # Exponential hold, then a short approach to each incoming peak.
 attack=np.exp(-1/(.019*SR))
 tail=np.exp(-1/(.026*SR))
 def relax(a,co):
  # In bounded chunks, avoiding exponent underflow in a long program.
  b=np.zeros_like(a);h=.0
  hold=np.power(co,np.arange(1,4097,dtype='float64'))
  for i in range(0,n,4096):
   q=a[i:i+4096]
   z=hold[:len(q)]
   rr=np.maximum.accumulate(np.maximum(q/z,h))*z
   b[i:i+len(rr)]=rr;h=rr[-1]
  return b
 smoothed=np.maximum(ratio,relax(ratio,tail))
 look=relax(ratio[::-1],np.exp(-1/(.0027*SR)))[::-1]
 gain=np.maximum(smoothed,look)
 gain=ndimage.uniform_filter1d(gain,size=74)
 reduction=dict(max_db=round(float(gain.max()),3),mean_db=round(float(gain.mean()),4),
                active_pct=round(float(np.mean(gain>.1)*100),2))
 return y*db(-gain[:,None]),reduction
def meters(path):
 cmd=['ffmpeg','-hide_banner','-nostdin','-threads','1','-filter_threads','1','-i',str(path),'-map','0:a:0','-vn','-sn',
      '-af','loudnorm=I=-14.55:TP=-1.5:LRA=14:print_format=json','-f','null','NUL' if sys.platform=='win32' else '/dev/null']
 p=sp.run(cmd,stdout=sp.PIPE,stderr=sp.PIPE,text=True,encoding='utf-8',errors='replace',check=True)
 v=p.stderr
 section=v[v.rfind('{'):v.rfind('}')+1]
 obj=json.loads(section)
 return {k.replace('input_',''):float(n) for k,n in obj.items() if k.startswith('input_')}
def measure(source,parts):
 program=decode(source)
 results=[]
 for contact,clip,hit in parts:
  tp=contact.frame/F
  try:evidence=stage.find_hit(program,clip,tp,hit/SR)
  except ValueError as ex:
   print('Missing timing evidence',contact.action,ex,flush=True)
   evidence=dict(delay_ms=None,correlation=None,evidence='weak')
  results.append(dict(**contact.obj(),**evidence))
 return results
def report(source,parts,name):
 match=measure(source,parts)
 writejson(R/('align-'+name+'.json'),match)
 print('timing',name,len(match),'landmarks',sum(i['evidence']=='match' for i in match),'matches',flush=True)
 for q in match:
  if q['evidence']!='match' or abs(q['delay_ms'])>.41:
   print(' ',q,flush=True)
 return match
def normalize(y,target=-14.57,cap=-2.45):
 meter=pyln.Meter(SR)
 before=meter.integrated_loudness(y)
 y=y*db(target-before)
 y,curve=compressed(y,cap)
 after=meter.integrated_loudness(y)
 if abs(after-target)<.39:y*=db(target-after)
 print('Premix',round(float(before),3),'->',round(float(after),3),'gain behavior',curve,flush=True)
 return np.ascontiguousarray(y,'f')
def master(file,dst):
 sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-filter_threads','1','-i',str(file),'-ac','2','-ar',str(SR),
         '-c:a','aac','-b:a','256k','-movflags','+faststart','-map_metadata','-1',str(dst)],check=True)
def arrangement(parts,fx,raw,name='mix',amount=0.):
 guard.budget(D,10)
 y=pocket(raw,1 if amount<=0 else 1.18)+fx*db(amount)
 y=normalize(y)
 file=R/(name+'.wav');m4a=R/(name+'.m4a')
 sf.write(file,y,SR,subtype='FLOAT')
 master(file,m4a)
 stats=meters(m4a)
 print(name,stats,flush=True)
 report(m4a,parts,name)
 return stats
def prepare(test=False):
 aux,parts=program_parts()
 print('Foley',len(parts),'contacts',peak(aux),lufs(aux),flush=True)
 writejson(D/'cues.json',[c.obj() for c,_,__ in parts])
 sf.write(R/'effects.wav',aux,SR,subtype='FLOAT')
 raw=thematic()
 settings={'mix':0.}
 if test:settings.update({'air':-3.1,'ink':2.4})
 summary={}
 for name,g in settings.items():
  stats=arrangement(parts,aux,raw,name,g)
  summary[name]=stats
 writejson(R/'mix-checks.json',summary)
def audit_final(source):
 fx,parts=program_parts()
 m=report(source,parts,'master')
 public=[]
 for q in m:
  row={k:q[k] for k in ('frame','action','delay_ms','correlation','evidence')}
  if row['evidence']!='match':row['delay_ms']=None;row['correlation']=None
  public.append(row)
 writejson(D/'matches.json',public)
 return m
if __name__=='__main__':
 pi=math.pi
 if '--verify' in sys.argv:audit_final(D/'final.mp4')
 else:prepare('--test' in sys.argv)


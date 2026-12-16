"""Independent score and effect stems, mastering, and direct-contact checks.

Run only via projects/queue_run.py. Nothing in work/ or review/ is a public stem.
"""
from striker import *
sys.path.insert(0,str(ROOT.parent.parent/'cinetic-studio'/'scripts'))
from stage import find_hit
import argparse

SCORE_HITS=[
 (27,27.17,'The blue verb unrolls to the right of DeepL Pro'),
 (54,54.0,'The second half of the first sentence opens'),
 (320,320.4,'“Do” arrives beside the blue “you”'),
 (427,427.2,'The German condition switches to white'),
 (480,480.6,'The German language selector settles'),
 (667,667.2,'The first Formality menu drops open'),
 (800,800.4,'The translated side begins moving to the centre'),
 (1094,1093.7,'“Hast du” settles under the selected option'),
 (1547,1547.3,'The organ returns just before “Prefer” gives its P to “Pick”'),
 (1707,1707.2,'“eine Minute” comes to the front'),
 (1854,1853.6,'The full revised German message returns'),
 (1974,1973.6,'Three letters remain as the rest of the German line falls away'),
 (2001,2000.6,'“new” fits beside “client”'),
 (2320,2320.4,'The writer’s half of the closing sentence opens at the crease'),
 (2517,2517.2,'The two English readings meet in one word'),
 (2544,2544.2,'The blue paper just clears the Y'),
 (2559,2558.6,'The complete DeepL signature appears')
]
DESIGN_LABELS={
 5:'The opening name takes its first impression',
 134:'The surrounding words release the highlighted “you”',
 228:'The navy edge crosses the middle of “You pick the tone.”',
 635:'“Try formal.” turns into place beside the toolbar',
 704:'“Formal tone” is pressed in the menu',
 880:'“your” replaces the pronoun “Sie”',
 974:'“Formal” rises out of the selected option',
 1045:'“Informal tone” is pressed in the menu',
 1200:'The verb and pronoun change to the dark field',
 1286:'The two pairs of letters pass above and below one another',
 1387:'The pair changes back to the familiar form',
 1680:'“Moment” is selected in Alternatives',
 1747:'The blue n leaves the baseline in “Minute”',
 1788:'The n lands on the end of the article',
 2108:'The two outer leaves of “client” turn around the shared letters',
 2249:'The paper seam crosses the formal address',
 2486:'The two interior words fold into the closing seam'
}

def gesture_folio():
 out=[]
 # A contact, then a short moving brush. Leave the score's answering rim clear.
 out.append(load_press(0))
 out.append(event(134,page_note(9,1.66,55,-1.7,.16),-30.5,.04,.12))
 out.append(event(228,page_note(0,1.04,48,1.2,.37,72),-25.45,-.04,.18))
 out.append(event(635,page_note(5,1.37,50,-1.4,-.17),-29.1,-.116,.13))
 out+=answer_knob(1)
 out.append(event(880,page_note(19,1.39,53,-2.8,-.091),-29.5,.07,.11))
 out.append(event(974,page(3,1.16,8100).flip(),-31.0,.07,.11))
 out.append(event(1200,page_note(11,.98,52,1.3,-.08,60),-25.6,-.057,.154))
 out+=corners(1)
 out+=gift_arc(1)
 first=page(4,1.24,7980)
 second=page(16,1.34,10500)
 opening=tine(59,first,.43,ring=.16)
 closure=tine(62,second,.61,ring=.22)
 turn=layers([(first.db(-28),0),(second.db(-31.8),105.4),
              (opening.db(-31.4),.6),(closure.db(-34.2),110.)],'outer leaves')
 out.append(event(2108,turn,-27.1,.139,.11))
 out.append(event(2249,page_note(-1,1.52,51,.1,-.29,135),-27.46,-.044,.16))
 out.append(event(2486,page_note(13,1.47,54,-.8,.0),-29.5,0,.15))
 return sorted(out,key=lambda item:item[0])
def curve(points,n=N):
 # Gain control points. All changes are in dB and have flat end velocities.
 assert points[0][0]==0 and points[-1][0]==2700
 a=np.empty(n,'f')
 for (f,g0),(k,g1) in zip(points,points[1:]):
  l=at(f);r=at(k)
  a[l:r]=float(g0) if g0==g1 else g0+(g1-g0)*h(lin(r-l))
 return a
def music_curve():
 return curve([(0,0.),(190,0.),(222,-.86),(265,0.),(610,0.),(676,-.35),
   (702,-1.1),(731,-.62),(760,.14),(852,.11),(941,-.36),(1034,-.41),
   (1048,-1.15),(1087,-.14),(1162,0.),(1199,-1.12),(1221,-.12),
   (1269,-.85),(1286,-1.5),(1310,-.52),(1367,-.41),(1385,-1.19),
   (1412,0.),(1456,.35),(1499,.06),(1548,0.),(1653,0.),(1680,-1.12),
   (1703,.18),(1714,.31),(1746,-1.54),(1758,-.72),(1777,-1.24),
   (1788,-1.62),(1818,.38),(1871,0.),(2050,0.),(2108,-1.06),
   (2140,-.25),(2184,.12),(2250,-.67),(2317,.2),(2450,0.),(2539,-.56),
   (2587,0.),(2700,0.)])
def ink_foley_curve():
 return curve([(0,-.42),(122,0.),(197,.4),(637,-.26),(900,-.6),
   (1195,.02),(1441,-.15),(1707,0.),(1788,.36),(1860,.1),(2108,.28),
   (2249,0.),(2486,.39),(2700,0.)])
def compose_options(variant=5,sfx_db=0.):
 # Each gesture and the recorded band are independent up to the mix.
 x=bed(variant=variant)
 v=gesture_folio()
 f=np.zeros_like(x)
 for frame,take in v:
  at0=at(frame)-take.hit
  put(f,take.samples,at0)
 x*=db(music_curve())[:,None]
 f*=db(ink_foley_curve()+sfx_db)[:,None]
 f[:secs(.015)]*=h(lin(secs(.015)))[:,None]
 return x,f,v

def note_onset(x,expected):
 # Detect local energy growth in 1.5 ms windows. Flux locations were first
 # identified on the full recording and moved here with the two source cuts.
 mark=at(expected);lo=mark-secs(.05);hi=mark+secs(.05)
 a=mono(x[lo:hi]).astype('f8')
 b=bp(a,3150,None,N=1)
 def envelope(z):
  k=secs(.0015)
  return np.sqrt(np.maximum(0.,np.convolve(z*z,np.ones(k)/k,'same')))
 d=secs(.0024)
 p=envelope(a);q=envelope(b)
 z=(p/(.001+peak(p)))+.72*q/(.001+peak(q))
 m=z[d:]-z[:-d]
 dt=(lo+np.arange(len(m))+d*.5-mark)/S
 # Permit the attack to lead the picture if it really does.
 k=int(np.argmax(m*np.exp(-(dt/.015)**2)))
 return lo+k+d//2
def references(music,takes,path):
 audio={};items=[]
 for frame,rough,action in SCORE_HITS:
  k=note_onset(music,rough)
  a=music[k-secs(.072):k+secs(.213)].copy()
  audio['hit'+str(frame)]=a
  items.append(dict(frame=frame,action=action,source='edited score',ref=secs(.072),
        recorded_sample=k,program_ms=round(1000*k/S,4)))
 for frame,source in takes:
  if frame not in DESIGN_LABELS:continue
  label=source.label
  l=max(0,source.hit-secs(.072));r=source.hit+secs(.213)
  audio['hit'+str(frame)]=source.samples[l:r].copy()
  items.append(dict(frame=int(frame),action=DESIGN_LABELS[frame],source=label,
         ref=source.hit-l,recorded_sample=at(frame),program_ms=round(frame*1000/60,4)))
 items.sort(key=lambda c:c['frame'])
 if len(items)!=len(set(row['frame'] for row in items)):raise ValueError('duplicate cue')
 np.savez(path/'probes.npz',**audio)
 write_json(path/'registered.json',items)
 return items
def direct(y,path,print_all=False):
 rows=json.loads((path/'registered.json').read_text('utf-8'))
 sources=np.load(path/'probes.npz')
 out=[]
 for row in rows:
  f=row['frame'];ref=sources['hit'+str(f)]
  m=find_hit(y,ref,f/60,row['ref']/S)
  out.append({k:row[k] for k in ('frame','action')}|{k:m[k] for k in ('delay_ms','correlation','evidence')})
  if print_all or m['evidence']!='match' or abs(m['delay_ms'])>14:
   print(f'{f:4d}  {row["source"][:24]:24} {m["delay_ms"]:6.2f} ms  {m["correlation"]:.3f} {m["evidence"]}')
 sources.close()
 return out
def aac(infile,outfile):
 sp.run(['ffmpeg','-hide_banner','-v','error','-y','-threads','1','-i',str(infile),
  '-map_metadata','-1','-map','0:a:0','-vn','-ar','48000','-ac','2','-c:a','aac',
  '-b:a','256k','-movflags','+faststart','-movie_timescale','60000',str(outfile)],check=True)
def write_json(path,items):
 path.write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def meter(y):
 data={'samples':len(y),'rate':S,'lufs':round(integrated(y),3),
       'dbtp_4x':round(float(invdb(peak(true_samples(y)))),3),
       'peak_dbfs':round(float(invdb(peak(y))),3),
       'correlation':round(float(np.corrcoef(y.T)[0,1]),4),
       'mono_lufs':round(integrated(mono(y)),3),
       'tail_dbfs':round(float(invdb(peak(y[N-secs(.05):N]))),2)}
 return data
def make(number,variant=5,sfx_db=0.,ceiling=-1.98,target=-14.62):
 dest=ROOT/'work'/('mix'+str(number))
 dest.mkdir(exist_ok=True,parents=True)
 guard.budget(ROOT,10)
 music,fx,takes=compose_options(variant,sfx_db)
 info=references(music,takes,dest)
 print('contacts',len(info),'rms',invdb(rms(music)),invdb(rms(fx)),flush=True)
 mix=master(music+fx,target,ceiling)
 dump(dest/'program.wav',mix,pcm=True)
 aac(dest/'program.wav',dest/'program.m4a')
 dec=read(dest/'program.m4a')
 print('decoded',len(dec),'padded',len(dec)-N,flush=True)
 results=meter(dec[:N])
 results.update(dict(requested_target=target,requested_ceiling=ceiling,suspension=variant,sfx=sfx_db))
 print(results,flush=True)
 write_json(dest/'audio.json',results)
 direct_hits=direct(dec[:N],dest,True)
 write_json(dest/'early-hits.json',direct_hits)
 join_reel('played'+str(number),[dec[at(a):at(b)] for a,b in [(0,211),(595,780),(1481,1565),(1720,1810),(2460,2580)]])
 if number==1:
  join_reel('papersA',[fx[at(a):at(b)] for a,b in [(0,57),(100,168),(181,258),(603,665),(680,722),(819,919),(947,1103),(1150,1234)]])
  join_reel('papersB',[fx[at(a):at(b)] for a,b in [(1220,1456),(1636,1823),(2060,2161),(2181,2284),(2440,2541)]])
 guard.budget(ROOT,10)
 return results
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('number',type=int)
 p.add_argument('--variant',type=int,default=5)
 p.add_argument('--sfx',type=float,default=0.)
 p.add_argument('--ceiling',type=float,default=-1.98)
 p.add_argument('--target',type=float,default=-14.62)
 a=p.parse_args()
 make(a.number,a.variant,a.sfx,a.ceiling,a.target)


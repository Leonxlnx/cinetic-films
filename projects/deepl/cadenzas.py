"""An internal score-reading sheet made from the decoded pass.

The upper trace is absolute picture change in a phone-size receiver.
The lower trace is audio amplitude measured in 800-sample stereo blocks.
Each bar has the length of one actual readable interval. Marks under it are
the declared contact frames. It is an index for judging pace, not an
automatic measure of artistic quality or onset detection.
"""
from paper import *
import json

STEPS=540
CHART_WIDTH=1620
X0=80
RATIO=CHART_WIDTH/STEPS
PAD=66
ROW=228
SOUND=0xff4a667b
TICK=0xffdee9f1
ALT=0xffa4bdd2
ACT=0xffe6f4ff
MOVEMENT=0xff0070c9
DARK=0xff0f2b46
SAMPLE=0xff32806c
PULSE=60*60/135

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def compress_label(s,size,width,left,top,c,color):
 m=U(s,size,0.,0.,500,align=0)
 if m.w>width:
  if width/m.w<.69:return
  size*=width/m.w
 U(s,size,left,top,500,align=0).draw(c,color)

def flats(flags,offset,length):
 # Report actual runs as inclusive first frame and exclusive last frame.
 flags=np.asarray(flags,dtype=np.int8)
 edges=np.diff(np.r_[0,flags,0])
 return [[int(a)+offset,int(b)+offset] for a,b in
   zip(np.flatnonzero(edges>0),np.flatnonzero(edges<0)) if int(b-a)>=length]

def words(plan):
 free=[0,0,0]
 for beat in plan:
  if beat['kind']=='brand':phrase='DeepL'
  elif beat.get('line'):phrase=beat['line']
  else:continue
  start=beat['readable'];end=beat['read_until']
  lane=next(i for i,t in enumerate(free) if t<=start)
  free[lane]=end
  yield start,end,lane,phrase

def chart(p,folder,decoded):
 rows=math.ceil(p.count/STEPS)
 delta=read(folder/'paired-deltas.json')
 cues=read(ROOT/'work/mix1/registered.json')
 plan=read(ROOT/'edit.json')
 lines=list(words(plan))
 vis=np.zeros((p.count,2),np.float64)
 for f,maxdiff,mad,pct in delta:
  vis[f-p.start]=mad,pct
 present=np.zeros(p.count,dtype=np.int8)
 for first,last,_,_ in lines:
  a=max(0,first-p.start);b=min(last-p.start,p.count)
  if b>a:present[a:b]+=1
 # Use both channels, with a noise floor of -54 dBFS.
 power=decoded.reshape(p.count,800,2)
 pos=np.linspace(0,len(power),9).astype(int)
 energy=np.concatenate([np.mean(np.square(power[a:b]),axis=(1,2),dtype=np.float64)
           for a,b in zip(pos,pos[1:])])
 level=np.clip((54+10*np.log10(energy+1e-14))/47,0,1)
 rise=np.clip(np.arcsinh(vis[:,0]/.07)/np.arcsinh(22/.07),0,1)
 s=sk.Surface(X0*2+CHART_WIDTH,PAD+rows*ROW+86)
 c=s.getCanvas();c.clear(WHITE)
 U('Which you?    /    '+p.name.capitalize()+'   ·   60 fps',23,X0,31,500,align=0).draw(c,NAVY)
 U('Picture change',15,X0+900,30,500,align=0).draw(c,MOVEMENT)
 U('Audio level',15,X0+1055,30,500,align=0).draw(c,SOUND)
 U('Score',15,X0+1183,30,500,align=0).draw(c,MID)
 U('Foley',15,X0+1277,30,500,align=0).draw(c,SAMPLE)
 U('Reading interval',15,X0+1411,30,500,align=0).draw(c,NAVY)
 for row in range(rows):
  first=p.start+row*STEPS
  stop=min(p.stop,first+STEPS)
  top=PAD+row*ROW
  start=top+84;base=top+143;btm=base+39
  def x(t):return X0+(t-first)*RATIO
  for i in range(math.ceil(first/PULSE),math.ceil(stop/PULSE)):
   px=x(PULSE*i)
   rule(c,(px,start),(px,btm),1.25,ALT if i%4==0 else TICK,False)
  for i in range(math.ceil(first/60),math.ceil(stop/60)):
   px=x(i*60)
   U(str(i)+' s',14,px,top+2,500,align=0).draw(c,MID)
  for l,r,k,label in lines:
   if r<=first or l>=stop:continue
   x0=x(max(l,first));x1=x(min(r,stop))
   yy=top+29+21*k
   rect(c,x0,yy-9,x1,yy+9,ACT)
   compress_label(label,14,x1-x0-7,x0+4,yy,c,NAVY)
   if l>=first:rule(c,(x0,yy-9),(x0,yy+9),1.75,BLUE,False)
   if r<=stop:rule(c,(x1,yy-9),(x1,yy+9),1.,MID,False)
  for values,direction,amount,color in [(level,1,39,SOUND),(rise,-1,55,MOVEMENT)]:
   edge=[(x(first),base)]
   edge.extend((x(j+.5),float(base+direction*amount*values[j-p.start])) for j in range(first,stop))
   edge.append((x(stop),base))
   poly(c,edge,alpha(color,.88))
  rule(c,(x(first),base),(x(stop),base),1.,NAVY,False)
  for cue in cues:
   f=cue['frame']
   if f<first or f>=stop:continue
   color=MID if cue['source']=='edited score' else SAMPLE
   xx=x(f+.5);lo=top+191
   poly(c,[(xx-4,lo+6),(xx,lo),(xx+4,lo+6)],color)
   U(str(f),14,xx,lo+17,500).draw(c,color)
  rule(c,(X0,top+221),(X0+CHART_WIDTH,top+221),1.,TICK,False)
 notes=PAD+rows*ROW
 U('Quarter notes at 135 BPM on a nine-second grid. Figures mark the intended contact frame.',17,X0,notes+20,450,align=0).draw(c,NAVY)
 U('Blue shows the logarithmically compressed mean pixel change at 384 × 216. Grey shows the decoded stereo RMS level.',16,X0,notes+48,400,align=0).draw(c,MID)
 save(s,folder/'score-map.png')
 # Only long, unusually low-motion intervals need an individual reread.
 quiet=flats((vis[:,0]<.035)&(vis[:,1]<.0006),p.start,42)
 return dict(chart='score-map.png',readable_union=int(np.sum(present>0)),
    simultaneous_reading=int(np.sum(present>1)),longest_transitions=flats(present==0,p.start,35),
    low_motion=quiet,visual_basis=[384,216],audio_basis=[48000,800,2])


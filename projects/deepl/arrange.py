"""Live pulse under a suspended question. Phrase edit, address rhythm, and n."""
from instrument import *
SPLICES=[(14,48),(32,32)]
BAR_14=round(BAR*14)
RETURN=round(BAR*14.5)

def roll_off(y,lo,hi):
 q=h(lin(hi-lo))
 y[lo:hi]*=(1.-q)[:,None]
def thin_band(music,level=-44):
 # Extract the recorded instrument's own upper subdivision. A short room
 # preserves air between taps and the leading horn of the next phrase.
 k0=BAR_14-secs(.05);k1=RETURN+secs(.02)
 v=bp(music[k0-secs(.08):k1],7250,14600,N=4)[secs(.08):]
 v*=float(db(level)/max(1e-6,rms(v)))
 return k0,cut(v,.082,.062)
def paper_time(level=-40):
 # The same paper grains as the letter lift. No canned percussion.
 out=np.zeros((RETURN-BAR_14,2),'f')
 t0=np.random.default_rng(16)
 for i,k in enumerate([0.,-5.,1.,-8.,3.,-4.,2.,-3.]):
  j=i%3
  a=rub(.109,.721+(.069 if j==1 else 0.),48+i,1990)
  t=lin(len(a))
  y=a*np.sin(np.pi*t).clip(min=0)**1.11*np.exp(-t*1.72)
  w=secs(.0045)
  target=round(i*BAR/16)+t0.integers(-w,w)
  y=bp(y,4560,10900,N=3)
  y*=float(db(level+k)/max(.000001,rms(y)))
  put(out,pan(y,.08*(-1)**i),target-secs(.025))
 return BAR_14,cut(room(out,.29,15),.009,.070)
def suspended(music,variant=1):
 if variant==0:return stop(music,1493.3333,1546.6667,3)
 if variant<0:return music.copy()
 y=music.copy()
 # Keep the organ's curved end, with the rate easing down only as it releases.
 depth,length=[(1,.275),(.50,.212),(.61,.231),(.75,.258),(.689,.247),(.707,.252)][variant]
 q=np.linspace(0,1,secs(length))
 z=np.clip((q-.052)/.948,0,1)
 speed=1.-depth*h(z)
 travel=np.r_[0,np.cumsum(speed[:-1])]
 lo=BAR_14+secs(.013)-round(travel[-1])
 hi=lo+len(q)
 a0=np.arange(lo,hi)
 y[lo:RETURN]=0
 for j in (0,1):
  y[lo:hi,j]=np.interp(lo+travel,a0,music[lo:hi,j])*(1.-h(np.clip((q-.43)/.57,0,1)))
 # A short band tail projected into the same room as the paper.
 early=secs(.21);piece=y[lo-early:hi]
 space=room(piece,.67 if variant==5 else .51,164)
 space[:len(piece)]-=piece
 wet=cut(space,.21,.068)
 put(y,wet,lo-early)
 if variant in (1,3,4,5):
  pos,upper=thin_band(music,-39.9 if variant==1 else -42.45 if variant==5 else -45.4)
  put(y,upper,pos)
 if variant>1:
  pos,scrub=paper_time(-49.65 if variant==5 else -44.1 if variant in (3,4) else -42.1)
  put(y,scrub,pos)
 # Open the pickup before the leading edge. No sample duplication at the seam.
 l=RETURN-secs(.062)
 k=h(lin(RETURN-l))[:,None]
 y[l:RETURN]+=k*(music[l:RETURN]-y[l:RETURN])
 return y
def bed(full=None,variant=4):
 if full is None:full=read(SCORE)
 return suspended(sequence(full,SPLICES,True),variant)

def event(f,a,lvl,pos=0.,space=.095):
 g=a.db(lvl).turn(pos,space,f+5)
 return f,g
def arc(variant=1,scale=0.):
 # Hold on the selected n, then the arch has a little intake and return.
 g=ride(variant).db(-35.25+scale)
 t=at(1744)+g.hit
 return [
   event(1747,arc_pickup(variant),-28.0+scale,.08,.105),
   (t/SPF,g),
   event(1788,arc_landing(variant),-26.65+scale,-.054,.155)]
def choices(variant=1):
 return [
   event(704,wood(55,.70,4,0),-26.4,.15),
   event(1045,wood(61,.844,5,variant),-26.85,-.02),
   event(1680,wood(66,.91,6,variant),-27.0,-.08)]
def project(takes,f0,f1,music=None,push=0.0):
 first=at(f0);last=at(f1)
 out=music[first:last].copy() if music is not None else np.zeros((last-first,2),'f')
 for f,source in takes:
  start=at(f)-first-source.hit
  put(out,source.samples,start,db(push))
 return cut(out,.017,.041)
def join_reel(name,segments,silence=.23):
 parts=[]
 for y in segments:
  parts.append(mono(y));parts.append(np.zeros(secs(silence),'f'))
 listen(name,parts)
def studies():
 guard.budget(ROOT,10)
 src=read(SCORE)
 m0=sequence(src,SPLICES,True)
 m=suspended(m0,4)
 print('base RMS',invdb(rms(m)),'integrated',integrated(m))
 for v in range(5):
  mm=suspended(m0,v)
  a=mono(mm[BAR_14:RETURN])
  w=a[:8*secs(.1)].reshape(8,-1)
  print('break',v,np.round(invdb(np.sqrt(np.mean(w*w,axis=1)))).astype(int))
 join_reel('air',[project([],1445,1635,suspended(m0,j)) for j in (0,1,2,4)],.13)
 join_reel('air-mid',[project([],1469,1573,suspended(m0,j)) for j in (1,2,3,4)])
 guard.budget(ROOT,10)
 join_reel('arc-notes',[project(arc(j),1710,1810,k) for k in (None,m) for j in (0,1,2)])
 join_reel('keys',[project(choices(1),f-31,f+30,k) for k in (None,m) for f in (704,1045,1680)])
 join_reel('paper',[x.db(-27).samples for x in
  [page_note(0,1.02,52),page_note(-1,.93,55),page_note(-2,1.6,58),
   page_note(4,.71,49),page_note(5,.9,53),page_note(8,.73,59),
   page_note(11,1.3,49),page_note(13,1.11,54),page_note(19,.911,58),
   page_note(16,.73,49)]])
 join_reel('resonance',[felt(n,1.,.254,tone=z,seed=n).db(-27).samples for z in ('skin','wood','shell','bar') for n in (46,55,61,73)])
if __name__=='__main__':studies()


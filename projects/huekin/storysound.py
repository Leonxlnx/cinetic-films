"""The contact score. The glass family belongs to ink and the dry family to print."""
from chime import *
import single as film

@dataclass(frozen=True)
class Mark:
 frame:int
 action:str
 take:Take
 duck:float=0.
 pre:float=.071
 recover:float=.182
 def cue(self):return {'frame':self.frame,'action':self.action}
 def in_mix(self,buffer):self.take.at(buffer,self.frame*FRAME)
 def gain(self,levels):
  # Asymmetric, smooth dips on the families sharing the front of the image.
  for sign,length in [(-1,self.pre),(1,self.recover)]:
   n=clock(length)
   indices=self.frame*FRAME+sign*np.arange(n)
   indices=indices[(indices>=0)&(indices<N)]
   dip=.5+.5*np.cos(math.pi*np.arange(len(indices))/n)
   levels[indices]=np.maximum(levels[indices],dip*self.duck)

def chisel():
 # One stroke for each actual incision. Five different glass resonances from
 # three packets of dry paper. The fifth opens to a short bright fifth above G.
 seq=[]
 for k,hz in enumerate((392,494,588,784,1175)):
  x=skin((3,2,3,2,3)[k],1.26+k*.11)
  x=struck(x,hz,.159+k*.065,.78,1,.28)
  seq.append((k*25.,x.level(-18+1.3*k).pan(-.19+.075*k)))
 return layer(*seq)

def organize():
 # Teeth of the actual lightness ramps. Their different heights set the
 # resonant frequency and the left/right trim. The highest impulse lands
 # when the two control points cross one another.
 rows=[]
 for j in range(12):
  u=(.5+j)/12
  f=685+u*38
  height,color,t=film.length(f,u)
  pressure=height/482.
  x=skin(j%2+2,1.58+.42*pressure)
  # Quieter, finer overtones of the actual open chord. Scale color
  # continues to affect the brightness of each paper attack.
  hz=[1659,1318,987,880,784,659,493.88,659,784,880,987,1318][j]
  c=struck(x,hz,.161+.191*pressure,.75+.17*pressure,1,.26)
  rows.append(((f-704)*1000/60,c.level(-22+2.7*pressure).pan(.87*(u-.5))))
 return layer(*rows,(0,tooth(.447).level(-21.8).pan(.03)),(0,skin(2,.97).level(-17.7)))

def on_target(pitch,seed):
 # The same two soft contact sounds for both design solutions.
 color=bulb(3,pitch,.405,.49).level(-15.8)
 cut=skin(3,seed).level(-19.1)
 return layer((0,color),(0,cut),(-2,tooth(.85).level(-22.8)))

def slice_sound():
 # Identical strip inventory on the paper and the arrow. The relative bar
 # weight and a parabolic speed curve turn a page edge into a short grain roll.
 seq=[]
 for j,(l,r,t,b,m,n) in enumerate(film.interval_list()):
  u=(j+.5)/25
  transit=2045+18*(1-(1-u)**1.44)
  end=.007+.012*(b-t)/25
  q=cut('paper',7.243+(j%4)*.008,7.243+(j%4)*.008+end,.82+.64*u,250,6500,.0007,.005,'peak')
  seq.append(((transit-2057)*1000/60,q.level(-21+1.5*math.sin(math.pi*u)).pan(.22+.07*u)))
 return layer(*seq, (0,skin(2,.76).level(-13).pan(.32)),(105,skin(4,1.73).level(-17).pan(-.24)))

def track_roll():
 # No pitched oscillator swept over the edit. The color ramp itself tunes
 # a wet brush and short strands of paper run under the meter's tick marks.
 curve=[film.tune(f).value for f in range(1007,1097)]
 ink=split(curve,6,1.42).level(-15.2).pan(0,-.55)
 rows=[(0,ink)]
 for k in range(3,10):
  x=skin((2,3)[k%2],1.32+k*.07)
  hz=622-31*k
  z=struck(x,hz,.22,.85,0,.06).pan(.45-.1*k).level(-25+1.2*math.sin(math.pi*k/9))
  rows.append(((k-6)*53,z))
 return layer(*rows)

def imprint():
 # A brief stopping consonant under a much lighter paper release.
 base=skin(3,.58).level(-15.7)
 second=struck(skin(2,.86),147,.257,.8,1,.73).level(-15.4)
 top=skin(5,1.53).level(-20.3)
 return layer((0,base),(0,second),(55,top))
def index():
 # Call back the calibrated teeth at the exact times at which the hue pointer
 # passes each of eight measured stops, from the right toward the left.
 seq=[]
 for j in range(9):
  x=film.POS[2]-j*(film.POS[2]-film.POS[1])/8
  lo,hi=2165.,2232.
  for k in range(17):
   f=(lo+hi)*.5
   if x<film.edit_pos(f):lo=f
   else:hi=f
  angle=math.sin(j*math.pi/8)
  hit=struck(skin(3,1.215+.06*j),[370,440,554,660,740,880,985,1110,1480][j],.257,.87,2,.157)
  seq.append(((f-2198)*1000/60,hit.pan((x-.5)*.84).level(-25+2.7*angle)))
 seq.append((0,brush(4,.91,True).level(-27.6).pan(-.06,-.57)))
 return layer(*seq)

def score():
 marks=[]
 def add(f,text,q,level,pan=0,duck=0,pre=.061,tail=.171,width=0):
  a=q.pan(pan,width).level(level)
  marks.append(Mark(f,text,a,duck,pre,tail))

 add(24,'The two shoulders part through the opening words',brush(0,1.29),-24.,.06,.5,.132,.166,-.45)
 add(74,'The color chip settles on the selected pink',bulb(3,784,.422,.36),-21,.18,1.44)
 add(161,'The chip touches the lower right of the gallery arch',layer(
   (0,bulb(2,493.88,.63,.36).level(-14)),(27,brush(0,.92,True).level(-21)),
   (4,struck(skin(2,.63),197,.185,.88,0,.12).level(-16))),-18.5,.205,1.75,.093,.239)
 add(224,'A dark ink stroke travels through the pale date',brush(5,1.09,True),-26.1,-.03,.79,.137,.143,.54)
 # The first brand appearance belongs to the music. Do not cover its downbeat.
 add(324,'The crossbar of the e opens through the whole line',skin(1,.83,True),-22.1,.12,.87,.066,.247,-.22)
 add(397,'A purple shoulder crosses the middle of the paired colors',layer(
  (-287,brush(0,1.34).level(-20).pan(-.28)),(0,bulb(1,587.33,.355,.47).level(-17).pan(.22)),
  (434,brush(2,1.5,True).level(-22).pan(-.12))),-24,.0,.72,.15,.23)
 add(588,'The two colored surfaces seat in the editor',layer(
   (-14,skin(3,.97).level(-17).pan(-.38)),(68,skin(2,.85).level(-17).pan(.38))),-21.7,0,1.12)
 add(644,'The two roles connect through Pair',layer(
   (-12,skin(2,.92).level(-19)),(0,bulb(5,439.96,.29,.58).level(-17)),
   (3,tooth(.52).level(-20.4))),-18.47,.0,1.7)
 add(704,'The two handles cross on the rising contrast scale',organize(),-20.45,0,1.46,.244,.348)
 add(813,'The minimum settles on 4.5 to one',layer((0,struck(skin(3,1.24),523.25,.285,.47,1,.17).level(-16)),(3,tooth(.65).level(-22))),-19.8,-.11,1.39)
 add(883,'The protected pink spreads over the measurement scale',brush(4,.99,True),-27.2,.04,.48,.173,.198,-.46)
 add(941,'The background pin depresses',fasten(660),-16.8,.23,3.54,.088,.202)
 add(1053,'The moving text handle draws the ink down in lightness',track_roll(),-22.12,0,1.28,.291,.424)
 add(1095,'The measured color clears the target for the first time',on_target(986.92,1.46),-16.7,-.17,2.9)
 add(1177,'The repaired date lifts to the crest of the ink',layer(
   (-57,brush(7,1.21,True).level(-18.9).pan(-.1,.55)),
   (0,skin(5,.69,True).level(-18)),(0,struck(skin(2,1.28),329.6,.636,.81,2,.06).level(-21))),-20,0,2.1,.314,.345)
 add(1218,'The lettering presses back into the arch',imprint(),-23.17,0,.78)
 add(1324,'The five incisions begin to fold into white',chisel(),-19.1,0,2.06,.098,.308)
 add(1391,'The underline of white opens into the ink control',brush(2,1.24,True),-27.1,-.13,.45,.081,.235,.43)
 add(1516,'The same pin lands on the white text control',fasten(660),-16.8,-.11,3.05,.08,.2)
 add(1586,'Pink runs under the lettering from the right-hand control',
  split([film.rewrite_time(f).value for f in range(1554,1651)],7,1.29),-22.6,-.05,1.27,.232,.264,-.41)
 add(1650,'The new background meets the contrast target',on_target(986.92,1.46),-16.96,.03,2.66)
 for i,(f,hz,what) in enumerate([(1795,440,'Site'),(1816,587.33,'Ticket'),(1838,880,'Sign')]):
  note=struck(skin(2 if i==0 else 3,1.32+.14*i),hz,.233,.63,2,.37)
  add(f,'The link reaches the '+what+' check',note,-18.45+.53*i,(-.29,0,.29)[i],1.28,.071,.172)
 add(1966,'The site prints contract into the stamp and first ticket punch',imprint(),-18.32,-.13,1.76)
 add(2057,'The printed bars close into the entrance arrow',slice_sound(),-22.11,.0,1.13,.177,.265)
 add(2198,'The arrow travels through the linked hue scale',index(),-21.71,0,1.35,.392,.423)
 add(2271,'The first linked violet returns to the site',skin(5,1.37),-23.25,-.11,.85)
 add(2320,'Ticket stock replaces the masthead under the same words',skin(2,.99),-22.2,.09,1.09)
 add(2369,'The violet sign arrives under the fixed line',skin(3,.78),-21.7,.16,1.14)
 add(2437,'May 16 completes the invitation',bulb(6,585.4,.53,.42),-20.4,0,1.26)
 add(2548,'The invitation gives way to the two shoulders of the mark',layer(
  (0,struck(skin(3,.74),196,.43,.50,0,.12).level(-17.7)),(14,skin(5,1.22).level(-20.1).pan(.16)),
  (0,bulb(3,784,.966,.36).level(-16.1)),(473,skin(1,.94,True).level(-26.1))),-17.9,0,.52)
 assert len({m.frame for m in marks})==len(marks)
 return marks

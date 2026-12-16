"""Scored contacts. Each foreground sound has one physical source or a
pitched gesture made for a particular printed mark. No global click track.
"""
from conduction import *

@dataclass(frozen=True)
class Spot:
 frame:int
 action:str
 take:Gesture
 depth:float
 lead:float=.026
 release:float=.122
 def cue(self):
  return dict(frame=self.frame,action=self.action)
 def timing(self):
  return dict(**self.cue(),id=self.take.name,origins=self.take.origins,peak=round(db(peak(self.take.buf)),3),
              start=round((self.frame*SPF-self.take.hit)/R,6),count=len(self.take.buf),hit=self.take.hit,
              dip_db=self.depth)
 def add(self,y):
  self.take.mix(y,self.frame/F)
 def duck(self,y):
  if self.depth<=0:return
  pos=self.frame*SPF
  a,z=max(0,pos-samples(self.lead)),min(pos+samples(self.release),len(y))
  u=(np.arange(a,z)-pos)/R
  depth=np.cos(np.pi*.5*u/np.where(u<0,self.lead,self.release))**2
  y[a:z]*=np.power(10,-self.depth*depth/20)[:,None]

def score():
 def spot(frame,action,take,dip=.8,rise=.049,decay=.141):
  return Spot(frame,action,take,dip,rise,decay)
 # The first contact of the paper leads 'a two-page'. The harder second
 # motion inside the same take falls on the first opening of the gutter.
 spread=field('2213',.120,.062,.865,1.017,(240,9340),(.017,.175))
 yield spot(10,'The facing pages admit the second word',spread.shape(-15.9,(-.31,.27)),1.18,.047,.437)
 fold=field('0363',.495,.276,.865,1.314,(270,8250),(.049,.112))
 yield spot(119,'The two ink fronts fold across the first line',fold.shape(-19.1,(.25,-.11)),1.0,.07,.29)
 point=field('3233',.350,.245,1.078,1.212,(350,8030),(.024,.088))
 yield spot(181,'The Pen begins to trace the lower bank',point.shape(-17.71,(.21,-.18)),1.12,.039,.41)
 line=field('0245',1.775,1.02,2.139,1.415,(395,8140),(.17,.14))
 yield spot(334,'The river reaches the gap between river and bank',line.shape(-17.7,(.47,.12)),1.0,.13,.29)
 tile=group((0.,tine(391,421).shape(-19,-.02)),
            (0.,impulse('3233',3.55,.91).shape(-20.2,-.12)),name='point')
 yield spot(398,'Vector lands on its Studio button above the live curve',tile.shape(-16.,-.03),1.01)
 # A rounded sound for clipping, with the dry surface above the wood.
 nested=group((0.,impulse('0363',.705,1.23).shape(-15,.26)),
              (.007,tine(195.72,239,material='willow',brake=.85).shape(-16,.04)),
              (.04,tine(390.4,102,material='willow',brake=1.38).shape(-25,.18)),name='clip')
 yield spot(501,'The photo drops into the Riverbank layer',nested.shape(-15.66,.14),1.9)
 yield spot(545,'The water sample expands into individual cells',strokes().shape(-19.8,(.11,0)),.65,.03,.19)
 thumb=group((0.,impulse('1385',7.46,.63).shape(-12,0)),
             (.004,tine(391,139,material='tape',brake=2).shape(-18,.12)),name='select')
 yield spot(646,'The cyan Hue Shift control starts to move',thumb.shape(-16.53,-.17),1.16)
 bright=field('0245',2.725,2.11,3.519,.975,(495,9980),(.194,.227))
 yield spot(681,'Hue Shift reaches −51° in the cyan channel',bright.shape(-17.9,(.38,-.22)),1.5,.26,.33)
 leaves=field('2213',.475,.203,.778,1.47,(333,10000),(.057,.14),True)
 yield spot(766,'The color plate lifts from the photograph',leaves.shape(-18.1,(-.25,.25)),.92,.17,.22)
 blue=group((0.,impulse('3233',2.25,1.171,.108).shape(-15,-.17)),
            (.005,tine(293.65,228,brake=.92).shape(-16.,-.08)),name='child')
 yield spot(872,'HSL Shift Adjustment seats under the image',blue.shape(-17.68,-.14),.93)
 opened=field('0363',.31,.245,.451,1.53,(518,12730),(.011,.05))
 yield spot(939,'The text frame opens around Layout',opened.shape(-18.6,.07),.63)
 first=field('0221',8.18,8.07,8.676,.835,(277,8230),(.031,.119))
 yield spot(1012,'The lower edge of the frame becomes the baseline',first.shape(-21.54,(.23,-.27)),.68,.027,.2)
 wave=field('0245',1.36,.98,1.726,.92,(290,10150),(.067,.253))
 yield spot(1106,'The new line rides the top edge of the river',wave.shape(-20.,(-.24,.24)),1.55,.197,.31)
 wrap=group((0.,impulse('3233',5.525,.877,.07).shape(-16,0)),
            (.005,tine(325.2,309,brake=1.04).shape(-15.5,.04)),name='wrap')
 yield spot(1193,'Tight releases the square measure',wrap.shape(-18.36,-.09),.98)
 note=field('3233',2.555,2.329,3.399,1.74,(392,9420),(.058,.107))
 yield spot(1316,'The adjective enters the note',note.shape(-20.67,(-.18,.17)),.89,.044,.328)
 # A half bar of open air exposes the instrument at 1420 before the drop.
 drip=group((0.,field('1385',4.505,4.432,4.766,.883,(187,8830),(.019,.059)).shape(-16,.08)),
            (.001,tine(493.55,175,material='glass',brake=1.2).shape(-25,-.12)),name='word')
 yield spot(1473,'River reaches its widest setting in the request',drip.shape(-18.6,.01),.31)
 dot=group((0.,impulse('0221',24.615,1.26,.056,(357,10834)).shape(-16.5,.1)),
           (.004,tine(311.17,211,material='willow',brake=.92).shape(-18,.11)),name='selection')
 yield spot(1621,'The middle node is selected',dot.shape(-18.22,.25),.9)
 bow=group((0.,flex(155.22,191.6,1823,.564,.023).shape(-29.5,.1)),
           (0.,field('3233',2.095,1.62,2.273,1.12,(325,9440),(.091,.123)).shape(-19.8,.18)),
           (-.023,field('0221',8.18,7.86,8.536,.964,(416,8500),(.119,.135),True).shape(-22.8,.08)),name='pull')
 yield spot(1678,'The moving edge passes through the instruction',bow.shape(-18.1,(.25,-.11)),1.1,.26,.21)
 stop=group((.003,tine(175.3,338,material='tape',brake=1.2).shape(-17.9,.05)),
            (0.,impulse('1534',.03,.77,.229,(358,9600),edge=.157).shape(-18.6,-.08)),
            (.012,impulse('0363',.495,1.186,.071,(420,9680),edge=.042).shape(-20.1,-.12)),name='release')
 yield spot(1704,'The point stops and reveals the extra bend',stop.shape(-15.43,-.11),1.8,.048,.29)
 # Three unequal taps from one pencil follow the three row changes.
 rows=group((0.,impulse('3233',5.525,1.23,.057).shape(-20.,.01)),
            (.005,tine(392.0,363,brake=2.).shape(-25.,.01)),
            (19/60,impulse('3233',2.25,1.54,.06).shape(-21.3,.25)),
            (19/60,tine(523.25,364,brake=2.01).shape(-24.6,.25)),
            (46/60,impulse('3233',3.55,1.09,.105).shape(-18.8,-.25)),
            (46/60,tine(262.83,365,brake=1.).shape(-21.,-.25)),name='measure')
 yield spot(1802,'The final phrase moves down to free a line',rows.shape(-16.33,(.09,-.08)),1.48,.046,.18)
 # The same water returns as print. Its movement reverses towards a single word.
 back=field('0245',2.405,2.074,2.942,1.214,(444,8310),(.173,.15),True)
 yield spot(1991,'Blue lifts out of the first column',back.shape(-16.44,(-.37,.08)),1.87,.12,.27)
 again=group((0.,impulse('3233',2.25,.89,.059).shape(-15.5,.1)),
             (.004,tine(293.65,228,brake=.92).shape(-16.,.14)),name='return')
 yield spot(2083,'The same adjustment row is selected again',again.shape(-17.75,-.16),.86)
 tide=group((0.,field('0245',1.36,.969,1.663,1.038,(350,9425),(.081,.138),True).shape(-20,.11)),
            (.428,impulse('1385',1.595,.714,.108,(520,8911)).shape(-25,.05)),name='recall')
 yield spot(2174,'The Hue Shift thumb reaches zero and turns back',tide.shape(-18.1,(.18,-.21)),1.37,.24,.21)
 press=field('3407',3.165,2.935,4.135,.913,(168,9300),(.165,.191))
 yield spot(2321,'The print preset catches and feeds the proof',press.shape(-18.02,(-.34,.27)),1.32,.08,.56)
 fly=field('2213',.475,.195,.807,1.29,(490,8770),(.067,.124))
 yield spot(2371,'The paper proof leaves to the right',fly.shape(-20.1,(.05,.51)),.49,.072,.16)
 stem=field('0363',.705,.376,1.077,.786,(353,9220),(.119,.253))
 yield spot(2416,'The vector and the photograph part company',stem.shape(-21.18,(.14,-.2)),.68,.076,.23)
 reg=group((0.,impulse('3233',7.6,1.11,.064).shape(-17.5,0)),
           (.007,tine(198.13,182,material='felt',brake=2.66).shape(-16.4,.06)),
           (.011,tine(396.16,182,material='willow').shape(-22,-.14)),name='registration')
 yield spot(2505,'The photo and its curve return to registration',reg.shape(-21.5,0),.55)
 last=field('2213',.475,.164,.833,.769,(354,8300),(.124,.231),True)
 yield spot(2543,'The closed folio opens to the green field',last.shape(-23.3,(-.09,.09)),.55,.064,.125)
 from string_tail import signed
 yield spot(2592,'The signature comes to rest',signed('B'),0)

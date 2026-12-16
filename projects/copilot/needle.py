"""One uninterrupted phrase of Wallpaper and a beat map of tactile contacts."""
from pin import *
from film import END
from hint import JUMP


class Pinboard:
    def __init__(self,m):
        self.mix=m
    def add(self,n,key,title,peak,speed=1.,pan=0.,band=None,**opts):
        self.mix.sound(key,n/60.,title,peak,speed=speed,pan=pan,band=band,**opts)
    def bed(self,n,title,level=-12.,speed=.44,pan=0.):
        self.add(n,'bong_001',title,level,speed,pan,(80,1265))
    def flip(self,n,index,title,level=-15.,speed=.77,pan=0.,reverse=False):
        self.add(n,f'book_flip.{index}.ogg',title,level,speed,pan,(122,3690),reverse=reverse,fade=(.102,.14))
    def key(self,n,index,title,level=-11.2,speed=.89,pan=0.):
        self.add(n,f'keypress-{index:03d}.wav',title,level,speed,pan,(82,6950))
    def dip(self,n,count,db,fade):
        self.mix.hold(n/60.,count/60.,db,fade/60.)

def start(p):
    p.bed(1.7,'First crease under tension',-11.1,.50,-.22)
    p.add(2.1,'switch_005','Catch the bevel',-13.8,.67,-.23,(98,3010),length=.18)
    p.flip(36.,5,'Travel the scored margin',-15.41,.532,-.18)
    p.add(39.2,'click_004','Pass the embossed Tab arrow',-11.9,.687,-.31)
    p.add(62.,'snd_close_map.wav','Reveal the violet plane',-16.1,1.065,.16,(182,4200),
          trim=.245,length=1.218,reverse=True,fade=(.19,.25))
    for j in range(6):
        p.add(69.+3.81*j,'tick_002','Front crease '+str(j+1),-13.62-.21*j,.66+.056*j,
              -.61+.214*j,(190,4500))
    p.key(111.4,12,'Six hinges take their places',-11.52,.653,.03)
    p.bed(115.91,'The first pattern settles',-11.27,.46)
    p.dip(100.,19.,-2.31,7.3)
    p.flip(148.8,4,'The printed seam opens',-14.55,.71,.12,True)
    p.add(153.,'click_005','Change',-11.21,.72,-.34)
    p.key(162.6,20,'One',-12.18,.92,.01)
    p.add(172.7,'click_003','Thing',-11.65,.83,.4)
    p.add(193.6,'switch_007','Set the word between the leaves',-16.25,.78,.26,(100,3670),length=.087)
    p.flip(234.,5,'Fold the question back into the file',-13.67,.66,-.14)
    p.add(247.7,'switch_005','The editor appears',-11.24,.73,.02,(83,5020),length=.18)
    p.dip(241.,12.,-2.16,7.44)
    p.key(271.0,28,'File in focus',-12.7,.78,-.31)
    p.add(340.2,'scratch_004','Move to the top argument',-18.2,.6,-.12,(180,2610),reverse=True)
    p.add(375.,'click_002','Select six',-9.17,.82,-.06)
    p.key(397.,3,'Enter one',-9.0,1.04,-.034)
    p.key(408.,30,'Enter two',-8.5,.98,.054)
    p.dip(390.,19.,-1.94,8.)
    p.flip(450.,4,'The caret opens the first row',-11.98,.65,.1,True)
    p.bed(455.,'First split travels through the print',-10.8,.39,.02)
    for j in range(6):
        k=488.+5.60*j
        p.key(k,(6,7,9,10,12,25)[j],'Leaf pair '+str(j+1),-14.47-.38*j,.62+.043*j,-.58+.22*j)
        p.add(k+.84,'tick_001','Dry leaf corner '+str(j+1),-15.9-.38*j,.72+.044*j,-.58+.22*j,(230,4920))
    p.flip(503.,5,'Tension in the green stack',-16.1,.78,.05)
    p.bed(541.8,'Unequal rows',-11.7,.39)
    p.dip(542.,13.,-2.47,8.35)
    p.flip(573.,4,'Separate the halves',-14.98,.81,.22)
    for j,key in enumerate(('And the','other','half')):
        p.add(586.+7.*j,'click_00'+str([2,4,5][j]),key,-12.1-j*.5,.69+.05*j,-.36,(150,6510))
    p.bed(617.,'Hold the question',-14.71,.535,-.28)
    p.add(696.,'snd_close_map.wav','Gather both surfaces',-13.86,.97,.16,(178,3390),trim=.23,length=1.128,fade=(.14,.24))
    for j in range(4):p.add(706.+4.4*j,'tick_004','Collect the edges '+str(j+1),-13.2-j*.57,.76-.045*j,.35-.15*j)
    p.key(735.5,2,'Paper becomes the gutter arrow',-10.67,.74,.1)
    p.bed(736.,'Set the arrow upright',-13.48,.57,.11)
    p.add(763.,'click_003','The suggestion lands in the gutter',-10.04,.74,-.47)

def navigation(p):
    p.add(830.,'click_001','Hover over the gutter',-15.7,.78,-.38)
    p.add(840.,'switch_007','Next Edit Suggestion menu',-13.22,.81,-.31,(210,3280),length=.085)
    p.add(900.,'tick_001','Go To or Accept',-12.14,.75,-.24,(132,4210))
    p.dip(894.,17.,-1.63,9.45)
    p.add(940.,'scroll_003','Blue light lifts the key',-17.54,.56,.05,(113,4730),reverse=True)
    stamp(p.mix,JUMP,pan=.19,pitch=.93)
    p.dip(JUMP-5,11.,-2.77,6.)
    p.flip(1024.,4,'Unroll the page',-15.02,.64,-.16,True)
    # Row centering times are read from the same clock that bends the file.
    from traverse import focus_row
    grid=range(1018,1319)
    for j,row in enumerate((10,11,12,13,17,18,19,20)):
        n=min(grid,key=lambda k:abs(focus_row(k)-row))
        pos=j%4
        p.flip(n,(5,4,6,8)[pos],'Turn the color at line '+str(row),-15.37-.595*pos,
               .83+.11*pos,(-.29+.17*pos)*(1 if j<4 else -1),j>=4)
        p.add(n+1.,('click_005','click_003','tick_004','click_001')[pos],
              'Ink hinge at line '+str(row),-12.7-.58*pos,.65+.116*pos,-.39+.22*pos,(121,4820))
    p.bed(1161.1,'Cross from leaf to iris',-11.27,.593)
    p.add(1168.6,'scratch_004','Take the turn between palettes',-17.07,.58,.12,(140,2340),reverse=True)
    p.key(1273.,9,'The gutter enters the frame',-13.1,.76,-.48)
    p.add(1305.3,'switch_006','Focus moves to the six',-12.34,.66,-.16,(190,3530),length=.124)
    p.bed(1316.,'The next change is ready',-12.12,.51,.02)
    p.dip(1299.,16.,-1.98,7.)
    p.add(1367.6,'scroll_003','Bring up the suggested twelve',-18.25,.61,.18,(114,2890))
    p.key(1393.5,12,'Proposed edit',-15.4,.74,.19)
    stamp(p.mix)
    ruffle(p.mix)
    p.dip(PRESS-6.,11.,-2.4,6.)
    p.dip(PRESS+112.,24.6,-1.7,10.8)

def close(p):
    p.dip(2017.,43.,-1.48,18.)
    p.flip(2086.5,4,'The program returns to the chevron',-17.35,.49,-.13,True)
    p.add(2140.,'snd_close_map.wav','Turn the complete print',-14.56,.81,.13,(173,3310),
          trim=.119,length=1.31,fade=(.22,.26))
    p.bed(2170.6,'Camera meets the centerline',-11.01,.45,-.04)
    for j in range(12):
        at=2186.+74.*(.5+j*.109)
        pan=-.66+.12*j
        p.add(at,('tick_002','click_002','click_004','click_005')[j%4],
              'Turn over fold '+str(j+1),-14.27-.13*j,.62+.035*j,pan,(130,5140))
        if j%3==0:
            p.flip(at+2.,(4,5,8,6)[j//3],'Reverse paper group '+str(j//3+1),-16.21,.86+j*.032,pan,True)
    p.key(2355.4,20,'Last return settles',-11.21,.675,.49)
    p.bed(2361.,'Impression on the reverse',-10.3,.44)
    p.dip(2334.,22.,-1.91,7.)
    p.add(2476.7,'click_005','Final seam lies flat',-12.,.82,.05,(151,4030))
    p.bed(2477.6,'Tail of the last beat',-14.22,.51)
def score():
    m=Mix(END/60.)
    m.music(fade=(.014,.29))
    m.music_gain=-15.9-meter(m.song)[0]
    m.song*=linear(m.music_gain)
    m.notes[0]['source_gain_db']=m.music_gain
    p=Pinboard(m)
    start(p);navigation(p);close(p)
    return m
def record(tag):
    m=score()
    print(tag,'song',meter(m.song),'sfx',meter(m.sfx),'cues',len(m.notes),flush=True)
    m.write(tag)
if __name__=='__main__':record('monitor')

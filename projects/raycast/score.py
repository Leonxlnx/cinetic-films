"""Scored Foley. Frames are always zero based, source times are in seconds.

'Around' and sweeps use a body landmark. Percussion marks the audible onset.
Pan positions use drawing units. All samples stay private working media.
"""
from project import *
from dataclasses import dataclass,replace
from functools import lru_cache

@dataclass(frozen=True)
class Take:
    frame:float
    action:str
    library:int
    mark:float
    before:float
    after:float
    rate:float
    db:float
    x:float=960.
    end:float=None
    hp:float=78.
    lp:float=12950.
    room:float=.62
    space:float=.6
    note:str=''
    @property
    def path(self):return D/f'sounds/bsb{self.library:04d}.wav'
    @property
    def witness(self):return bool(self.action)
    @property
    def tag(self):return f'{self.frame:g}-{self.library:04d}-{self.mark:g}'
    def cue(self):
        assert self.witness and self.frame==int(self.frame)
        return {'frame':int(self.frame),'action':self.action}

# Individual strikes. Use different takes for the rebounds.
HARD=[.08462,1.64502,3.35354,5.05317,10.48527,12.30048,14.00665,24.78642,
      28.06798,29.90733,31.57179,33.40725,35.04856,36.80094]
CLIPS=[.14719,.29304,1.11769,1.24562,2.15635,3.77879,5.38931]
FIBERS=[.10798,.48168,.83181]
F0=67.90 # the final guitar chord at this playback speed

def score(edition='main'):
    takes=[]
    def add(*a,**kw):
        q=Take(*a,**kw)
        takes.append(q)
    def ball(f,action,i,rate,db,x,cut=10500,space=.64):
        add(f,action,584,HARD[i],.023,.211,rate,db,x,lp=cut,room=.87,space=space)
    def paw(f,action,rate,db,x,space=.17):
        # A small dog's steps need a lighter low end than the field
        # recording. Leave room for the guitar below these attacks.
        add(f,action,1840,.92265,.048,.215,rate,db+.85,x,hp=235,lp=11600,room=.49,space=space)
    def peg(f,action,i,r,db,x):
        add(f,action,613,CLIPS[i],.021,.096,r,db,x,hp=190,lp=11300,room=.31,space=.42)
    def rib(f,action,i,r,db,x,end=None):
        add(f,action,13,FIBERS[i],.028,.172,r,db,x,end,hp=260,lp=9500,room=.36,space=.24)
    def whirr(f,action,r,db,x,end,space=.45):
        add(f,action,3325,.126,.100,.212,r,db,x,end,hp=142,lp=8550,room=.51,space=space,
            note='zipper body at first crest')
    def wind(f,action,r,db,x,end,space=.52):
        add(f,action,1798,.208,.182,.217,r,db,x,end,hp=150,lp=7500,room=.32,space=space,
            note='pass through center of air')
    def bell(f,partial,db,x,space=.25,tail=.32,action=''):
        add(f,action,10,2.68209,.025,tail,F0*partial/2736,db,x,hp=280,lp=7610,
            room=1.3,space=space,note='collar interval')
    def tag(f,action,db,x,partial=38.4):
        add(f,action,295,.1,.049,.204,F0*partial/4742,db,x,hp=425,lp=11100,
            room=.86,space=.29,note='little brass loop')
    def squeal(f,db,x,r=.43):
        add(f,'',3331,.0391,.028,.157,r,db,x,hp=285,lp=3550,room=.4,space=.22)

    # A quiet intake. The ball's change of size carries into its sound.
    add(7,'',1547,.357,.132,.308,1.37,-36.2,815,hp=410,lp=6200,room=.38,space=.16)
    ball(30,'Miso tips the large ball up with one nudge',0,.78,-17.8,1227,7900,1.8)
    squeal(30,-29.3,1227)
    ball(60,'The period lands beside fetch',4,1.37,-19.8,1112)
    ball(75,'',1,1.58,-24.4,1112)
    ball(85,'',3,1.83,-29.5,1112)
    wind(118,'The two words part around the illustration',.83,-28.3,810,1190)
    tag(158,'The collar swings as the trot stops',-29.8,1180)
    peg(226,'The period becomes a width handle',0,1.17,-25,1372)

    # A two-note pin, two crisp little cloth taps, a long textile pull.
    peg(299,'The left end pins to the cuff',1,.84,-23.9,774)
    peg(325,'The right end pins to the cuff',3,1.16,-23.6,1121)
    rib(365,'Repeat begins the fourth stripe',1,.88,-25.5,930)
    rib(377,'',2,1.15,-27.9,865)
    add(448,'The pale courses draw together at spacing 48',629,.716,.514,.106,1.18,-25.9,
        770,1150,hp=172,lp=8990,room=.55,space=1.27,note='grip tightens')
    whirr(467,'',.78,-28.9,1140,612)
    # The return to vector art has a deliberate rest.
    rib(566,'',0,.73,-30.5,1237,1560)
    rib(609,'',2,.77,-30.7,742,376)
    paw(645,'',1.45,-26.2,532)
    ball(710,'The event title catches its red period',5,1.52,-22.3,1183)
    # Leave room for the bass to articulate the square and upright layouts.
    tag(810,'',-30.5,1286,32)
    paw(862,'Miso touches down in the square',1.11,-23.8,963,.75)
    wind(947,'The Story pose rises through the title',.77,-28.5,1015,835)
    whirr(1057,'',1.18,-28.3,1003,945)

    # The opening game returns. Ground, nose and air have different roles.
    ball(1139,'The profile tosses the ball into the phrase',8,.91,-20.4,1074,8420,1.05)
    ball(1194,'The period hits the illustration baseline',2,1.53,-21.2,1320)
    ball(1211,'',3,1.61,-26.3,1320)
    if edition!='two':
        ball(1222,'',1,1.93,-30.7,1329,11100,.18)
    paw(1271,'The back paws leave the floor',1.41,-24.4,341,.77)
    ball(1284,'The period takes off again',9,1.6,-23.7,1399)
    wind(1318,'The vault passes over the lettering',.58,-27.8,363,1466)
    # The three returns form a pitched answer to the guitar. The last note
    # anticipates the same bell at root pitch when the dot locks into Wefto.
    for f,word,i,k,r,x in [(1380,'profile',5,16,.91,1753),(1437,'square',2,19.2,1.13,1168),
                           (1493,'Story',4,24,1.34,504)]:
        ball(f,'The '+word+' sends the ball back',i,r,-20.4,x,9700,1.17)
        # Clear the first two lower pitches where the guitar is busiest.
        bell(f,k,{1380:-25.6,1437:-27.,1493:-28.1}[f],x,tail=.18)
    ball(1554,'The ball docks as Poppy paint',11,1.5,-21.6,823,9400,.76)
    peg(1554,'',2,1.24,-26.4,823)

    # The same pitch travels through three documents. Linked paint has a
    # broader sound than a click, as on the magnified fabric.
    whirr(1624,'Cobalt opens across the profile',.73,-25.7,1650,1260,.83)
    rib(1637,'',0,.72,-28.3,1030)
    rib(1649,'',2,.95,-29.4,700,400)
    whirr(1807,'Poppy runs back across the linked pictures',.64,-26.1,430,1190,.83)
    rib(1834,'',1,1.16,-28.3,856,1432)
    rib(1973,'',2,1.42,-27.9,954)
    peg(1975,'Export engages for all four sizes',6,.87,-23.7,1145)
    tag(1983,'The confirmation tick draws in',-27.5,1063,32)
    wind(2041,'Four artboards become one course',.7,-26,1391,456,.7)

    # Feet on turf. One contact per pair is enough, with a second quieter
    # patter on selected strides. No fake looping steps between jumps.
    ball(2094,'The first bounce touches the path in the square',12,1.08,-20.1,910,11500,.73)
    paw(2100,'A front paw reaches the square',1.34,-23.2,748,.63)
    paw(2104,'',1.72,-29.4,791)
    paw(2115.5,'',1.51,-25.9,708)
    paw(2133,'A second stride starts on the square',1.29,-24,1013,.59)
    paw(2136.5,'',1.65,-30.5,1056)
    paw(2148.5,'',1.54,-26.3,972)
    ball(2155,'The second bounce sets up the long jump',7,1.21,-21,1488,10900,.81)
    wind(2194,'The long jump opens the park',.56,-27.2,720,1511)
    add(2219,'',1668,.684,.633,1.136,1.03,-36,1318,1020,hp=1110,lp=6040,
        room=.45,space=.06,note='distant bird')
    paw(2266,'A front paw meets the meadow',1.06,-22.7,1352,.7)
    paw(2272.5,'',1.24,-27.5,1384)
    ball(2280,'The raised nose catches the ball',10,.84,-21.4,1538,7500,1.08)
    paw(2284.5,'',1.26,-25.8,543)
    # A phrase of open air before the last toss.
    ball(2400,'Miso starts the final nose tap',6,1.08,-20.3,1521,8200,1.24)
    squeal(2400,-32,1521,.498)
    add(2441,'The knit closes down to three strokes',629,3.402,.389,.132,.89,-27.2,1210,793,
        hp=210,lp=9200,room=.48,space=.84,note='firm grip')
    ball(2491,'The short stroke rebounds the ball',13,1.39,-22.2,954,9550,.82)
    ball(2528,'The cap lands on the Wefto symbol',0,1.21,-18.9,956,10000,1.42)
    bell(2528,16,-24.5,953,.79,.42)
    # No late click or motion. Listen to the recording's own decay.
    if edition=='light':
        takes=[replace(q,db=q.db-1.6,space=q.space*.78)
               for q in takes if q.witness or q.library in (584,1840)]
    if edition=='bassy':
        takes=[replace(q,db=q.db-.85,hp=95,lp=7850) if q.library==1840 else q for q in takes]
    if edition=='music':takes=[]
    return sorted(takes,key=lambda q:q.frame)

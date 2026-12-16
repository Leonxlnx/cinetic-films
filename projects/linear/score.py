"""Next Stop, Harbor | production sound.

All sounds are cuts and transformations of cleared recordings in audio/.
Tracks are 48 kHz stereo. No model or online dependency.
"""
from foley import *

# CLOCKWORK is organized in 1.44 s cells with a 120 ms pickup.
# The cuts are at the annotation collapse, green insertion and map repair.
def music(board):
    raw=samples('clockwork',HZ,2)
    x=empty();pickup=sample(.12);bar=sample(1.44)
    cuts=[(0,0),(4,12),(8,32),(14,44)]
    for j,(at,take) in enumerate(cuts):
        a,b=at*bar,take*bar
        w=sample(.109) if j else 0
        n=min(N-a,len(raw)-b)
        if w:
            # The pre-roll fades by the next downbeat, before the pluck starts.
            t=np.linspace(0,1,w,dtype='f4')[:,None]
            p=t*t*(3-2*t)
            x[a:a+w]*=1-p
            x[a:a+w]+=raw[b:b+w]*p
        x[a+w:a+n]=raw[b+w:b+n]
    # Room for carriage and code. Narrow sub, retain the buoyancy of the upper register on phones.
    x=roll(x,32)
    x=tone(x,91,-2.3,.65)
    x=tone(x,480,1.8,.73)
    x=tone(x,1740,2.4,.51)
    x=stereo(x,0,1.06)
    keys=[
       (0,-2.7),(29,-1.7),(63,-2.8),(87,-3.3),(103,-5.7),(112,-9.6),(156,-9.6),(178,-1.4),
       (223,-2.3),(244,-5.2),(266,-1.9),(294,-2.1),(311,-4.8),(347,-2.2),
       (392,-2.2),(449,-3.),(476,-4.4),(502,-3.5),(538,-2.7),(569,-2.6),(589,-4.),
       (613,-1.8),(647,-3.3),(673,-6.8),(689,-6.),(698,-1.4),(740,-2.),
       (777,-1.8),(812,-3.2),(829,-3.3),(851,-2.7),(901,-3.9),(921,-6.3),(944,-10.2),(955,-2.2),
       (996,-1.3),(1023,-4.5),(1044,-2.4),(1096,-2.),(1130,-4.6),(1179,-2.6),
       (1220,-1.9),(1285,-3.1),(1319,-5.4),(1343,-2.),(1402,-1.6),(1453,-1.3),
       (1476,-1.9),(1532,-1.8),(1584,-4.2),(1618,-3.2),(1667,-.9),(1736,-.6),
       (1864,-1.8),(1913,-4.6),(1947,-7.8),(2008,-7.3),(2036,-2.2),
       (2085,-1.),(2149,-.9),(2188,-1.4),(2237,-4.1),(2264,-2.1),
       (2317,-2.4),(2334,-4.2),(2359,-5.),(2412,-4.3),(2438,-5.3),(2450,-2.2),
       (2484,-2.6),(2515,-4.),(2521,-2.),(2571,-1.4),(2591,-3.),(2700,-3.)]
    x=envelope(x,keys)
    if board.alt:
        # A missing pluck, a stopped test and a held breath at the platform.
        # The first and last rests rhyme. The middle one is much shorter.
        x=envelope(x,[(0,0),(55,.7),(92,.4),(111,-1.7),(120,-11.7),(149,-13.1),(160,-10.9),
                      (177,.7),(249,.1),(264,0),(340,-1.6),(351,.4),
                      (430,0),(468,-1.5),(486,-1.1),(503,.6),(522,-.7),(563,-.8),
                      (610,1.3),(666,.2),(676,-1.2),(699,.4),(809,0),(908,.2),
                      (920,-4.),(928,-17.),(948,-19.),(957,.4),
                      (1025,.5),(1038,-2.4),(1082,-.8),(1115,-.4),(1186,0),
                      (1270,-.7),(1330,-1.6),(1375,.3),(1564,.9),(1646,1.0),
                      (1794,.4),(1869,-.6),(1908,-3.3),(1920,-9.6),(1942,-18.7),
                      (1987,-19.8),(2013,-4.8),(2032,.6),(2183,.9),(2264,.8),
                      (2305,-.5),(2338,-2.),(2364,-1.9),(2406,-1.5),(2441,-2.),(2452,.9),
                      (2516,-1.8),(2534,.4),(2580,.3),(2620,.5)])
    fadex(x,.017,.24)
    board.stems['arrangement'][:]=x

def pulse(board):
    """The break from THE SHADOW WEEPS re-cut to the moving train."""
    def hit(part,f,pk,pan=0,rate=1,desc=None,room=None):
        at,pre,post,lo,hi,width={
           'heel':(247.755,.024,.274,47,7350,.57),
           'half':(248.65,.022,.196,94,9200,.73),
           'shoe':(249.248,.021,.267,68,5800,.56),
           'wire':(247.448,.038,.216,1350,14700,.72),
           'open':(247.153,.024,.236,1170,13200,.93),
           'crack':(246.552,.037,.196,136,7200,.84),
           'brush':(248.951,.035,.224,320,6340,.74),
        }[part]
        board.sound('strokes',f,'the',at,pre,post,pk,desc,rate,(.009,.053),
                    lo,hi,(.009,.031 if part=='crack' else .018),pan,width,reverb=room)
    # First interval has an audible gap for the question.
    hit('heel',7,-10 if board.alt else -11,0,1.09)
    hit('half',36,-15,-.14,1.23)
    hit('wire',51,-22,.21)
    hit('shoe',80,-16,.12,1.19)
    hit('open',165,-22,-.13,-1.2)
    hit('heel',180,-10.3 if board.alt else -12,0,1.12)
    hit('wire',221,-21,-.16,1.12)
    hit('half',266,-17,.16,1.2)
    hit('wire',331,-25,.24,.92)
    hit('half',353,-15,-.21,1.45)
    hit('open',382,-22,.1,.97)
    hit('shoe',403,-12,.18,1.02,'The selected map fits into the attachment.')
    hit('wire',425,-23,.1,1.09)
    hit('half',526,-18,-.07,1.1)
    # Around the pin, two stations latch on to the text. Only the plus gets the long tail.
    hit('open',562,-19,.09,-.87)
    hit('shoe',570,-14,.02,1.16)
    hit('wire',591,-22,-.25)
    hit('half',612,-16,.14,1.21)
    hit('wire',627,-24,-.19,1.15)
    hit('open',655,-22,.26,.81)
    hit('heel',698,-11,-.04,1.11,'The new station enters the green row.')
    hit('wire',713,-19,.18,.96)
    hit('half',749,-17,-.23,1.14)
    hit('shoe',785,-14,0,1.21)
    hit('wire',799,-22,.13)
    hit('open',828,-23,-.2,1.09)
    hit('half',843,-15,.08,1.11)
    hit('wire',879,-21,-.19,.96)
    hit('brush',936,-15.4 if board.alt else -17,.02,-.88,room='desk')
    # The terminal is a shorter rhythmic room.
    hit('heel',958,-9.4 if board.alt else -11,0,1.18)
    hit('wire',972,-21,-.21,.93)
    hit('half',987,-15,.12,1.13)
    hit('wire',1001,-20,.19,1.2)
    hit('shoe',1015,-18,.04,1.1)
    hit('crack',1032,-14,.08,1.31,'The test train settles on Harbor and the result turns green.','desk')
    hit('half',1044,-16,-.04,1.13)
    hit('open',1094,-21,.16,-1.25)
    hit('shoe',1110,-15,.12,.99)
    hit('wire',1145,-22,-.17)
    hit('half',1165,-14,.08,1.13)
    hit('wire',1182,-24,.24)
    hit('heel',1217,-14,0,1.12)
    hit('open',1246,-21,-.2,.96)
    hit('shoe',1267,-16,.03,1.11)
    hit('wire',1296,-24,.16)
    # Locomotive rhythm after the repair. The model expands this pattern to a room.
    for bar,accent in [(15,-.6),(16,.4),(17,0),(18,-.7),(19,.6),(20,.9),(21,-.1)]:
        f=7.2+bar*86.4
        if board.alt:accent+=.9
        if bar!=15:hit('heel',f,-12.1+accent,-.035,1.11)
        if bar in (16,19,21):hit('wire',f+14.4,-20.3+accent,.17,1.075)
        if bar!=18:hit('half',f+28.8,-16.2+accent,.08,1.19)
        hit('open',f+43.2,-23.3+accent,-.28,.97)
        if bar in (16,19,20):hit('brush',f+50.4,-19.8+accent,.24,1.16)
        hit('shoe',f+57.6,-14.5+accent,0,1.02)
        if bar!=21:hit('wire',f+72,-20.7+accent,.21,1.16)
    hit('open',2024,-24,-.16,-.88)
    hit('half',2038,-14,-.02,1.12)
    hit('wire',2059,-19,.12,.92)
    hit('heel',2081,-11,0,1.17)
    hit('open',2109,-23,-.17,1.08)
    hit('shoe',2139,-14,.05,1.11)
    hit('wire',2154,-22,.2)
    hit('heel',2167,-12,-.07,1.06)
    hit('half',2196,-15,.13,.98)
    hit('open',2218,-19,-.12,-1.12)
    hit('crack',2237,-15 if board.alt else -14,-.03,.96,'A pier crosses the train and restores the original illustration.','overpass')
    hit('shoe',2254,-12,0,1.1)
    hit('open',2282,-22,-.2,.85)
    hit('wire',2326,-21,.14,1.3)
    hit('half',2398,-18,.11,1.1)
    hit('wire',2412,-24,.07,.87)
    hit('heel',2455,-12,0,1.18)
    hit('half',2484,-15,.22,1.32)
    hit('open',2513,-22,.21,-.98)
    hit('shoe',2520,-14,0,1.35)
    hit('wire',2556,-21,-.16,.96)
    hit('heel',2592,-14,0,1.14,'The route resolves into the centered emblem.','bay')

def rail_fx(c):
    def train(f,peak,speed,pre,post,pan,lo,hi,desc=None,at=9.54,fade=None,dir=1):
        sf=(pre/abs(speed)*.77,post/abs(speed)*.89) if not fade else fade
        c.sound('rail',f,'3416',at,pre,post,peak,desc,speed*dir,sf,lo,hi,pan=pan,width=.8)
    def underground(f,at,pre,post,db,speed,fade,lo,hi,pan=0,desc=None,r=None):
        c.sound('rail',f,'3043',at,pre,post,db,desc,speed,fade,lo,hi,
                (.01,.02) if desc else None,pan,.83,reverb=r)
    train(64,-16.9 if c.alt else -15,.91,1.39,.66,(-.4,.43),95,4980,'The last carriage races through the middle of the opening.')
    underground(42,72.,.83,.66,-13.7 if c.alt else -15.8,1.08,(.36,.41),77,1670,(-.35,.4))
    underground(181,36.411,.085,.38,-14,1.11,(.02,.16),103,3600,.04,
                'The question parts like a set of train doors.','desk')
    train(245,-20.3 if c.alt else -18.5,1.97,.91,.75,(-.44,.41),137,5550,'Line 2 passes the gray stop.')
    underground(973,72.05,.46,.96,-20.6,1.48,(.243,.57),145,2400,(-.35,.18))
    train(1008,-22.3,1.3,.73,.52,(-.19,.17),163,3510,at=12.24 if c.alt else 9.54)
    underground(1126,36.41,.054,.4,-19.5,-1.29,(.19,.021),263,3820,(-.17,.23))
    train(1446,-22.,1.24,.91,.73,(-.25,.39),124,3210,at=14.375 if c.alt else 9.54)
    underground(1554,72.,1.1,.96,-19.,1.22,(.672,.55),96,2307,(-.35,-.18))
    train(1617,-21.5 if c.alt else -20.,.89,.94,.86,(-.23,.19),203,4500)
    underground(1727,72.,1.27,2.77,-17.8,1.04,(.8,.94),89,2583,(-.22,.13))
    underground(1868,75.84,1.26,1.33,-18.3,.94,(.86,1.1),78,1893,(.21,0.))
    train(2147,-18.4,1.14,1.19,1.32,(-.38,.33),118,7700,at=11.49 if c.alt else 9.54)
    underground(2279,72.,1.4,1.06,-16.7,.94,(.76,.81),68,1837,(-.38,.18))
    underground(2345,36.412,.08,.56,-13.6,.93,(.025,.254),105,4800,.16,'The front passenger door starts to open.','quay')
    underground(2368,37.596,.24,.24,-15.4,1.13,(.099,.123),116,4490,-.093,'The sliding leaves reach their stops.','quay')
    if c.alt:
        underground(1920,11.38,.94,.7,-19.4,1.06,(.68,.64),153,1588,(-.23,.04))
        c.sound('rail',2356,'3043',35.8,.28,.29,-18.3,None,.82,(.19,.17),285,6190,
                pan=(.12,-.14),reverb='quay')
        c.sound('rail',2421,'3343',5.723,.23,.157,-19.6,None,.739,(.13,.14),424,2370,
                pan=(-.13,.18),reverb='quay')
    # A pitch-shifted, filtered fragment of the actual TER door. Leave the low double-clunk.
    c.sound('rail',2443,'3343',5.953,.46,.19,-11.9,'The doors meet before the train departs.',.946,(.224,.139),61,870,(.011,.012),.08,.72,reverb='overpass')
    train(2492,-14.8,1.09,.98,.69,(-.38,.48),90,4740,'The train clears the sentence on its last pass.')

def mechanical(c):
    def draw(f,at,pre,post,level,rate=1,pan=0,desc=None):
        if c.alt:level-=3.4 if f!=1608 else 1.15
        c.sound('controls',f,'3236',at,pre,post,level,desc,rate,(.044,.076),
                573,5955,local=(.022,.031) if desc else None,pan=pan,width=.58,reverb='desk')
    def key(f,src,at,db,rate=1,pan=0,desc=None):
        if c.alt and f not in (284,679):db-=1.7
        c.sound('controls',f,src,at,.042,.105,db,desc,rate,(.01,.026),
                148,10600,(.014,.016),pan,.84,reverb='desk')
    def arc(f,db,rate,pan,desc=None):
        if c.alt:db-=1.1
        c.sound('controls',f,'1795',.338,.257,.325,db,desc,rate,(.086,.096),128,5960,local=(.018,.032),pan=pan,width=.68)
    key(72,'0321',1.258,-13.4,1.2,0,'The Harbor badge breaks away from the carriage.')
    arc(193,-18.3,-.89,(.17,-.2))
    key(284,'1738',.128,-12.3,1.02,.21,'Annotate switches to Commenting in Browser.')
    draw(303,1.738,.182,.226,-19.8,1.06,(-.16,.15),'The selection is drawn around the missing stop.')
    key(319,'0810',7.16,-13.1,.78,-.01,'The numbered comment expands over Harbor.')
    arc(377,-18.1,.83,(-.19,.27),'The marked stop travels toward the attachment near the upper right.')
    key(486,'0321',.786,-16.1,1.23,-.17)
    if not c.alt:arc(589,-19.8,-1.11,(.16,-.22))
    arc(612,-17.1,1.27,(.29,-.34),'The pin brushes the distance between the station names.')
    key(631,'0810',15.609,-19.,1.18,-.2)
    key(650,'0810',15.815,-18.,1.29,.17)
    key(679,'0321',2.343,-11.8,.81,-.15,'The annotation lands at the insertion sign.')
    draw(805,.549,.212,.242,-18.,-.95,(-.21,.25),'The green selection narrows around the station literal.')
    key(840,'0810',8.01,-16.1,.87,.19)
    draw(912,1.31,.127,.153,-16.3,1.16,(.04,.16),'An underline grows under the expected station.')
    arc(934,-19.4,-.79,(-.19,.28))
    arc(1130,-20.1,.91,(.03,.2),'The moving test line crosses into the browser preview.')
    draw(1258,2.39,.37,.45,-21.7,.84,(.2,-.12))
    draw(1608,1.67,.88,.84,-20.3,-1.34,(-.32,.42),'The miniature harbor replaces the map along its contours.')
    arc(2061,-19.5,-.69,(-.31,.32),'The sail crosses the camera between the model and the print.')
    arc(2231,-20.1,1.28,(.33,-.37))
    if not c.alt:draw(2546,.411,.13,.18,-20.5,1.08,(-.08,.14))
    key(2580,'0810',16.613,-16.2,.93,.01)

def dock(c):
    # A single isolated tine from the crossing bell, re-pitched to the musical figure.
    def ring(f,pitch,db,pan=0,desc=None,room='quay'):
        if c.alt:db-=2.2 if f!=2592 else .8
        c.sound('water',f,'0899',1.365,.029,.827,db,desc,pitch/3289,(.008,.334),620,5760,
                (.022,.024),pan,.51,reverb=room)
    ring(108,1046.5,-15.6,.15,'The dot strikes the bottom of the question mark.')
    ring(209,698.46,-18.4,0,'The falling dot touches the missing stop.')
    if not c.alt:
        ring(496,1046.5,-23.9,-.14,None,'desk')
        ring(510,1396.91,-23.6,.01,None,'desk')
    ring(686,1567.98,-21.5,-.23)
    ring(1043,1174.66,-19.9,.13)
    ring(1315,1174.66,-17.8,.09,'The repaired line lands on the Harbor station.')
    ring(1329,1760,-20.,-.11)
    ring(1936,1174.66,-16.6,.08,'The articulated train reaches the bay platform.','bay')
    ring(1950,1567.98,-20.,-.15,None,'bay')
    ring(2306,1396.91,-16.,0,'The new stop appears on the line above the train.')
    ring(2319,2093.,-22.,.17)
    ring(2592,1046.50,-17.,0,None,'bay')
    ring(2592,1567.98,-22.,.08,None,'bay')
    c.sound('water',1694,'2573',99.5,3.8,4.2,-23.1,None,1.,(.97,1.31),437,7400,pan=(-.29,.21))
    c.sound('water',1962,'2573',111.57,1.78,1.13,-27.1 if c.alt else -23.4,None,.87,(1.24,.84),514,5100,pan=(.22,-.13),reverb='bay')
    if c.alt:
        c.sound('water',1968,'2573',97.9,1.94,1.7,-23.8,None,.86,(1.12,.94),204,7485,pan=(-.26,.14))
        c.sound('water',2606,'2573',71.2,.92,1.8,-33.5,None,1.03,(.82,1.65),376,6110,pan=(.19,-.04))
    c.sound('water',2380,'2573',100.06,.87,.97,-24.4,None,1.28,(.42,.45),541,7700,pan=(-.14,.11))

def produce(name='take'):
    guard.budget(P,10)
    c=Console()
    c.alt=name!='first'
    for fx in (music,pulse,rail_fx,mechanical,dock):
        print('Preparing',fx.__name__,flush=True)
        guard.budget(P,10);fx(c)
    c.release()
    total=empty()
    for stem,x in c.stems.items():
        total+=x
        print(stem,take_peak(x),flush=True)
    total=fadex(total,.025,.225)
    total=roll(total,24.)
    out=master(total)
    listen(out,name)
    print(len(c.cues),'tracked gestures',len(c.edits),'source regions',flush=True)
    if name!='first':
        from align import probe
        probe(MIXFILE)
        if not all((DECK/f'first{i}.wav').is_file() for i in range(3)):return
        for i,(l,r) in enumerate([(0,14.7),(14.6,29.8),(29.7,45)]):
            clips=[]
            for original in [('first',[(0,15.92),(15,30.36),(29.7,45)]), (name,[(0,15.92),(15,30.36),(29.7,45)])]:
                base=original[1][i][0]
                wav,hz=sf.read(str(DECK/(original[0]+str(i)+'.wav')),dtype='float32')
                assert hz==HZ
                span=[(0.,3.9),(5.7,8.9),(10.7,13.7)] if i==0 else [(0,2.4),(4.9,7.8),(10.2,13.95)] if i==1 else [(1.,4.7),(7.7,11.3),(12.,15.28)]
                v=np.concatenate([fadex(wav[sample(a):sample(b)].copy(),.012,.052) for a,b in span])
                clips.append(signal.resample_poly(v.mean(axis=1),1,3))
                clips.append(np.zeros(int(HZ/9),'f4'))
            sf.write(str(DECK/('compare'+str(i)+'.wav')),np.concatenate(clips),16000,subtype='PCM_16')
if __name__=='__main__':produce(sys.argv[1] if len(sys.argv)>1 else 'take')


"""Score, physical effects and perspective. b0 is 32 beats ahead of the reveal."""
from score import *
from premiere import accent
from rhythm import SPRITZ
TOTAL=round(84*BEAT*FPS)

def backing(s):
    # The source performance runs continuously. Perspective narrows at the
    # midpoint of the ice canal. Sync never depends on a video seek.
    song=read(A/'Cold Funk.mp3',CHANGE+s.first*BEAT,s.num)
    t=s.t
    if len(song)>round(71.*BEAT*RATE):
        # The ending repeats a matching bar from later in the performance.
        # The source and destination onsets are 272 beats apart.
        index=round(71.*BEAT*RATE)
        final=read(A/'Cold Funk.mp3',LEAD+(452+71.)*BEAT,len(song)-index)
        a=window(t[index:]+32.,71.09,71.49)
        song[index:]+=a[:,None]*(final-song[index:])
    u=dial(t,-2.77,-.80,.056)
    distant=band(song,136.,1800.)
    gain=db(-2.-u*4.68)
    s.x+=(song*(1.-u[:,None]*.78)+distant*(u[:,None]*.74))*gain[:,None]
    # The rising surf runs backwards. A single continuous sample at the hinge
    # protects the zero crossing as time starts to run forward again.
    middle=25.+8.*BEAT
    scene=shore(middle,round(56*BEAT*RATE)+12)
    waves=band(scene,394.,9800.)
    scale=band(shore(25.,514*800),394.,9800.)
    waves/=max(np.sqrt(np.mean(scale**2)),1.e-6)
    wash=dial(t,-8.8,-7.42,-4.75)+1.08*dial(t,-2.63,-1.49,.18)+.78*dial(t,.12,1.9,3.8)+.33*dial(t,2.4,4.2,6.)
    index=np.minimum(len(waves)-1,np.abs(np.rint(t*BEAT*RATE)).astype('i'))
    # Let the final guitar decay unmasked as the last bead settles.
    hush=1.-.854*window(t+32.,78.06,82.08)
    s.x+=waves[index]*(db(-29.5)*(.12+wash)*hush)[:,None]

def listening(s):
    def play(label,source,b,volume,pan=0.,speed=1.,**opts):
        s.place(label,source,b-32.,volume,pan=pan,speed=speed,**opts)
    t=s.t+32.
    # A scant breath before the glass touches. The room returns through the button.
    room=window(t,13.43,15.77)*window(t,17.26,17.026)
    dip=dial(t,16.761,16.956,17.148)
    s.x*=db(-4.2*room[:,None]-3.4*dip[:,None])
    play('Cross the glass','glass_002',13.79,-30.,.21,.641,reverse=True)
    play('Open into blue','bong_001',14.076,-22.,.01,.36)
    play('One hook','glass_004',14.092,-27.,-.23,.561)
    play('Other hook','glass_005',14.294,-28.,.27,.719)
    play('Button ready','tick_002',14.91,-25.,-.11,.8)
    play('Incoming bead','glass_003',16.321,-26.,.72,.714,reverse=True)
    play('Shazam press','click_002',17.,-19.,.18,.88,room=.065)
    play('Shazam contact','drop_003',17.018,-17.,.19,.71)
    play('Pressure','bong_001',17.018,-18.,.06,.312)
    play('Listening opens','glass_001',17.231,-25.,-.17,.91,room=.21)
    play('Interlock','drop_002',19.426,-23.,-.19,.43)
    play('First channel','glass_003',19.64,-23.,-.32,.436,room=.272)
    play('Second channel','glass_006',19.908,-23.,.37,.625,room=.271)
    play('Change of scale','bong_001',20.,-22.,.07,.26)
    play('Spray near the bend','drop_004',21.099,-25.,-.32,.715)
    play('Over the rim','drop_001',22.285,-24.,-.48,.882)
    play('Crest','scratch_005',23.244,-26.,.14,.493)
    play('Lens clears wave','drop_001',23.61,-22.,.216,.36)
    surf=shore(4.38,min(s.num,round(25.1*BEAT*RATE)))
    water=band(surf,293.,8634.)
    water/=max(np.sqrt(np.mean(water**2)),1.e-6)
    gain=.19*dial(t,16.651,17.195,17.989)+.746*dial(t,19.14,20.085,20.721)
    gain+=.52*dial(t,20.36,21.08,21.93)+1.12*dial(t,21.19,22.94,23.721)
    gain+=.49*dial(t,23.1,23.58,24.22)
    s.x[:len(water)]+=water*(db(-31.25)*gain[:len(water)])[:,None]
def title(s):
    s.layer();s.spring()
    for j,(b,x,y,radius,speed) in enumerate(SPRITZ):
        s.place('Lens spray','drop_001',b,-23.+3.*log(radius/.03),x*.68,1.28+.09*(j%3),room=.14)
        s.place('Lens spray tail','glass_002',b+.017,-34.+2.*log(radius/.03),x*.57,1.23+.14*(j%2))

def cover(s):
    def play(label,source,b,volume,pan=0.,speed=1.,**opts):
        s.place(label,source,b-32.,volume,pan=pan,speed=speed,**opts)
    play('Print shutter','toggle_001',39.,-17.5,.03,.82)
    play('Print coating','scratch_005',39.06,-22.,-.11,.47)
    play('Second plate','switch_003',39.223,-22.,-.24,.653)
    play('Ink catches','glass_002',39.424,-24.,.29,.793)
    play('Pull to cover','close_002',39.638,-28.,-.193,.47)
    play('Sleeve left','scroll_001',39.815,-26.,-.51,.681)
    play('Sleeve right','scroll_002',39.843,-26.,.51,.704)
    play('Track found','pluck_001',40.,-20.,.038,.947)
    play('Vinyl lands','bong_001',40.076,-22.,.21,.416)
    play('Hand off to name','switch_002',41.163,-24.,-.193,.54)
    play('Artist focus','tick_002',41.37,-27.,-.33,1.19)

def lettering(s):
    def play(label,source,b,volume,pan=0.,speed=1.,**opts):
        s.place(label,source,b-32.,volume,pan=pan,speed=speed,**opts)
    for i in range(12):
        u=(i-5.5)/5.5
        play('Lift from artist line','tick_001',45.08+.048*i,-27.9,u*.59,.866+.043*i,room=.066)
        play('Letter touches groove','click_003',47.979+.038*i,-29.,u*.63,.681+.04*i,room=.055)
    play('Printing plate','scratch_005',45.225,-24.,-.33,.53,room=.06)
    play('Unfold','toggle_001',45.394,-22.,.19,.762,room=.142)
    play('Vinyl lift','bong_001',46.243,-22.,-.231,.347,room=.123)
    play('Outer rim','scratch_003',46.831,-28.,-.17,.329)
    play('Outer rim','scratch_004',47.176,-26.,.17,.493)
    play('Pressing','bong_001',48.,-21.,.0,.433)
    play('Lacquer','glass_002',48.451,-28.,.39,.647,room=.29)

def texture(s,event,start,duration,volume,pan=0.,seed=5408,surface="paper",room=.16):
    offset=(start-32.)-s.first
    i=round(offset*BEAT*RATE)
    length=round(duration*BEAT*RATE)
    if i>=s.num or i+length<0:return
    rng=np.random.default_rng(seed)
    t=np.arange(length)/RATE
    phase=t/(duration*BEAT)
    u=phase*phase*(3.-2.*phase)
    n=rng.normal(size=len(phase))
    def lane(x,low,high):
        a=band(x,low,high)
        return a/max(.0001,np.sqrt(np.mean(a*a)))
    pop=lane(rng.normal(size=len(t)),33.,211.)
    if surface=="vinyl":
        buzz=.59*lane(n,187.,775.)+.26*lane(n,1613.,4880.)+.19*lane(n,5801.,8820.)
        long=lane(n,51.,128.)
        cut=rng.random(size=len(t))
        speck=lane((cut>.996)*n,1480.,6885.)
        note=np.sin(2.*pi*(203.*t+443.*(t-.087*np.sin(10.*t))))
        wave=(.27*long+.19*buzz+.077*speck+.023*note)*(.84+.067*pop)
        wave*=dial(phase,.0,.685,1.)**.68
    else:
        body=.49*lane(n,320.,1269.)+.36*lane(n,1421.,3042.)+.26*lane(n,3823.,8279.)
        fray=.67*lane(n,359.,528.)+.25*lane(n,1573.,7374.)
        friction=np.maximum(.0,.71+.34*pop)
        wave=(body*friction+.48*fray)*dial(phase,.0,.486,1.)**.627
        wave*=.721-.223*np.sin(17.*phase)
    wave/=max(np.max(abs(wave)),.0001)
    angle=((2.*u-1.)*pan+1.)*pi/4.
    pair=wave[:,None]*db(volume)*np.stack((np.cos(angle),np.sin(angle)),axis=-1)
    s.ledger.append(dict(action=event,source='original synthesis '+surface,sample=i,frame=round(i/800),
                     beat=round(float(start-32.),5),seed=seed,pan=pan,level=volume))
    for j,k in enumerate([i,i+1211,i+2184]):
        b=max(k,0);e=min(k+len(pair),s.num)
        if b<e:s.x[b:e]+=pair[b-k:e-k,::(-1 if j==1 else 1)]*[1.,room,room*.68][j]
def binding(s):
    def play(label,source,b,volume,pan=0.,speed=1.,**opts):
        s.place(label,source,b-32.,volume,pan=pan,speed=speed,**opts)
    texture(s,'Groove under the camera',49.53,2.337,-21.,-.72,surface='vinyl')
    play('Roll into light','scroll_001',49.778,-28.,-.22,.48,room=.32)
    play('Needle settles','tick_001',50.384,-30.,-.59,.559)
    play('Needle settles','tick_002',50.467,-31.,-.47,.631)
    play('Needle settles','tick_001',50.674,-30.,-.61,.787)
    play('Needle settles','tick_002',50.891,-32.,-.31,.987)
    play('Lacquer pressed','glass_006',51.04,-27.,.21,.69,room=.22)
    play('Stylus lifted','switch_006',51.521,-25.,.031,.733)
    texture(s,'Board arrives',52.029,1.412,-20.3,.746,8188)
    play('Board arrives','scroll_003',52.742,-24.,-.43,.591)
    play('Fold one','toggle_001',53.35,-26.,-.312,.85)
    play('Set down','bong_001',53.456,-23.,.29,.49,room=.066)
    play('Fold two','toggle_002',53.637,-26.44,.38,1.026)
    texture(s,'Paper wraps',53.561,1.164,-19.,.623,8514)
    play('Hinge','scratch_002',53.841,-26.,-.38,.411)
    play('Flip','switch_004',54.126,-22.,.19,.695)
    play('Binder closes','bong_001',54.771,-18.,.06,.371,room=.076)
    play('Binder closes','close_002',54.773,-20.,.06,.58,room=.139)
    play('Second contact','tick_001',54.993,-25.,.28,.6)
    texture(s,'Sleeve clears lens',55.327,.67,-25.,-.19,1502)
def library(s):
    def play(label,source,b,volume,pan=0.,speed=1.,**opts):
        s.place(label,source,b-32.,volume,pan=pan,speed=speed,**opts)
    t=s.t+32.
    dip=dial(t,55.66,56.184,56.892)+.91*dial(t,59.328,60.229,61.398)
    s.x*=db(-2.44*dip)[:,None]
    play('Through the print','tick_001',55.661,-28.,-.4,.611,reverse=True)
    play('Through the print','glass_002',55.894,-26.,-.3,.673,reverse=True)
    play('Recently Found','pluck_002',56.188,-22.,-.31,.96,room=.146)
    play('Settle on cover','click_001',56.949,-26.,-.41,.74,room=.15)
    play('Slide down to navigation','scroll_003',58.986,-26.,.16,.65)
    play('Tab in focus','tick_002',59.541,-24.,.04,.84)
    play('Incoming bead','glass_003',59.786,-26.,.71,.89,reverse=True)
    play('Library contact','click_002',60.359,-19.,.01,1.08,room=.065)
    play('Library drop','drop_003',60.371,-17.,.01,.944)
    play('Tab pressure','bong_001',60.377,-22.,.01,.493)
    play('Blue note','glass_001',60.56,-24.,-.15,1.114,room=.16)
    play('Scroll one','scroll_002',61.016,-27.5,-.31,.54)
    play('Scroll two','scroll_003',61.183,-27.5,.31,.781)
    play('Scroll three','scroll_001',61.334,-28.,.34,1.22)
    play('Today','switch_006',61.852,-24.,-.19,.76)
def final_wave(s):
    if s.num<64*BEAT*RATE:return
    def play(label,source,b,volume,pan=0.,speed=1.,**opts):
        s.place(label,source,b-32.,volume,pan=pan,speed=speed,**opts)
    start=round(64.*BEAT*RATE)
    t=s.t[start:]+32.
    # The paper closes over the camera. Two short wall returns disappear
    # at the far end of the tube, where the acoustic horizon opens.
    tube=dial(t,68.44,69.624,70.577)
    dim=dial(t,70.07,70.731,71.69)
    size=window(t,74.986,75.577)*window(t,76.721,76.109)
    x=s.x[start:]
    core=band(x,183.,3533.)
    send=band(x,432.,7200.)
    floor=(.86*tube+.51*dim+.41*size)
    x*=db(-1.77*tube-3.18*dim-2.41*size)[:,None]
    x[:]=x*(1.-floor[:,None])+.914*core*floor[:,None]
    for k,g in ((931,.231),(1447,.116),(2033,.081)):
        x[k:]+=send[:-k,::-1]*(tube[k:]*g)[:,None]
    waves=band(shore(12.991,len(t)),191.,9687.)
    waves/=max(np.sqrt(np.mean(waves**2)),1.e-6)
    weight=.85*dial(t,64.654,65.426,66.488)
    weight+=.37*dial(t,66.23,66.83,67.64)+.533*dial(t,67.018,68.319,68.733)
    weight+=1.006*dial(t,68.3,69.354,70.711)+.31*dial(t,70.422,71.43,72.19)
    weight+=.48*dial(t,72.141,72.764,73.481)+.54*dial(t,75.019,75.545,76.469)
    weight+=.114*dial(t,76.231,78.03,80.291)
    x+=waves*(db(-29.71)*weight)[:,None]
    texture(s,'The print lifts',64.776,1.171,-20.,-.63,1822)
    play('Leading edge','scratch_002',64.908,-25.,.32,.611)
    play('Corner clears camera','switch_006',65.273,-23.,-.168,.71)
    play('Fold opens','bong_001',65.494,-20.,-.14,.363)
    play('Found','glass_002',65.89,-26.,-.11,.819,room=.23)
    play('Crest','drop_002',66.514,-24.,.29,.72)
    play('Roll down the photo','scroll_003',67.85,-25.,-.634,.581)
    texture(s,'Coasting along the edge',67.933,.996,-23.,-.571,4159)
    play('Paper edge','tick_001',68.495,-24.,.33,.68)
    play('Inside the wave','glass_006',68.69,-24.,.44,.326,room=.314)
    play('Inside the wave','glass_001',69.095,-27.,-.48,.495,room=.414)
    play('Far rim','drop_003',69.348,-24.,.31,.351,room=.233)
    play('Air clears','glass_002',69.936,-23.,-.12,.51,reverse=True)
    play('Sun','drop_004',70.601,-20.,.06,.526,room=.291)
    play('Bead lifts','bong_001',70.793,-22.,.076,.283)
    play('Light rolls away','glass_001',71.138,-25.,-.31,.423)
    play('Light rolls away','glass_005',71.39,-23.,-.68,.611)
    play('Ink contact','drop_003',71.452,-18.,-.61,.734)
    for i,b in enumerate((71.59,71.831,72.013,72.161,72.381)):
        play('Letters fill','drop_00'+str([2,4,1,3,2][i]),b,-23.,-.6+.259*i,.731+.11*i,room=.053)
    play('Dot','drop_003',72.634,-17.5,.58,.81,room=.12)
    play('Stop','click_002',72.652,-22.,.59,.881)
    play('Rebound','drop_001',73.023,-23.,.59,1.118)
    play('Last rebound','drop_001',73.384,-28.,.56,1.468)
    play('Ink changes','glass_004',73.014,-25.,-.18,.73)
    play('Dot lifts','pluck_001',75.155,-23.,.48,.63)
    play('Return to blue','glass_003',75.344,-24.,.39,.51,reverse=True)
    play('First hook','drop_003',76.231,-18.,.06,.639)
    play('First hook','scroll_002',76.309,-24.,.11,.463)
    play('Second hook','drop_001',76.531,-24.,-.18,.836)
    play('Second hook','scroll_001',76.619,-24.,-.171,.548)
    play('Overlap','glass_005',77.237,-24.,.12,.813,room=.22)
    play('Overlap','glass_006',77.541,-24.3,-.17,.944,room=.221)
    play('Pressed glass','bong_001',78.341,-25.,.0,.41)
    play('Last stop','click_002',78.516,-24.,.0,.791)
    play('Signature','glass_002',78.674,-26.,-.057,.61,room=.296)
def master(file,n=TOTAL,gain=6.4):
    s=Score(n,-32.)
    backing(s)
    accent(s)
    listening(s)
    title(s)
    cover(s)
    lettering(s)
    binding(s)
    library(s)
    final_wave(s)
    s.x*=db(gain)
    s.finish(file)
    return s
if __name__=='__main__':
    master(C/'whole.wav',round(39*BEAT*FPS))


"""Foley and accents for the second half of Thursday. All hit positions are film frames.
The keys are audio transients from an actual keyboard. The ripples are repeated recordings
with the same spatial positions and delays as the pictured slats, names and letters."""
import sys
from studio import A,D,P,Q,guard
sys.path[:0]=[str(P),str(Q)]
from sound import *
from groove import pad,rimnote,subkick

def velocity(mid=71,pre=.25,tail=.42,width=.86,tilt=-1.,delay=.043,seed=28):
    """Continuous sweep past a point. Share a phase clock with an actual recorded rush."""
    t=path(-pre,tail)
    k=1.-ease(t,-pre,tail*.44)
    v=tilt*7.65*(k-.5)
    close=np.exp(-.5*(t/(.128*tail+.044))**2)
    hz=freq(mid+v)
    theta=np.cumsum(2*np.pi*hz/R)
    y=.9*np.sin(theta)+.264*np.sin(theta*2.013+1.174)+.428*np.sin(theta*1.012)
    y*=close*(.76+.18*np.sin(theta*.062))
    span=Sound.of(y[:,None]*norm_pan(width*(1.-2*k)),round(pre*R)).to(-6.7)
    a=breath(pre+tail,seed,width,pre,.215*tail,3762.)
    b=sail(1).speed(.907/(pre+tail)).band(178.,3391.).narrow(.51).pan(-.21*width)
    return layers(span,a.to(-3.),b.to(-2.87).offset(delay)).to(0.)

def onset(midi,dt=.3,scope=.72,n=2):
    k=ring(midi,dt,.231,.137*dt,.00167,.046,17+n)
    bright=silver(.613+scope*.181,.034).to(-14.18)
    body=ring(midi-12.,dt,.51,.214*dt,.0023,.177,13+n).to(-2.12)
    return layers(k.to(-3.),body,bright,flick(n,.763+scope*.338).to(-1.6)).to(0.)

def lens(dt=1.1,key=64,seed=91):
    # Near and far bowed strokes cross in the same tonal region as the main pluck.
    t=path(.0,dt)
    w=ease(t,.0,.45*dt)*ease(t,dt*.985,dt*.71)
    attack=.634*dt
    sound=np.zeros((len(t),2),'f')
    k=0
    for j in (0,7,12,14,24,31):
        for direction in (-1,1):
            pitch=freq(key+j+.174*direction)*np.exp(.019*np.sin(t*4.631+1.67*k))
            phase=np.cumsum(pitch)*2*np.pi/R
            tone=np.sin(phase+.15*k+.26*np.sin(phase*1.997))
            level=.63/(1.+j*.103)
            sound+=(w*tone*level)[:,None]*norm_pan(.46*direction+.45*np.sin(2.61*t+k))
            k+=1
    s=Sound.of(sound,round(attack*R)).to(-1.4)
    sh=silver(.673,.191).offset(-.006)
    noise=breath(dt,seed,-.64,attack,.216,4164.)
    return layers(s,sh.to(-8.14),noise.to(-3.76)).to(.0)

def leaf(idx=0,rate=1.,sway=1.,down=.174):
    k=[1.586,1.818,1.938,2.057,2.262,2.377,2.552,2.788,3.102,6.506,7.084][idx%11]
    p=recording(1250,k,.086,down,rate,560.,10640.,.041,.02)
    a=layers(p,press_field(True).speed(rate*.883).to(-4.42))
    motion=norm_pan(.638*sway*np.sin(10.714*a.time*rate))
    return a.mul(motion).to(0.)
def spring(idx=0,rate=1.0,colour=0.):
    # Individual shutter positions. The whole winding action never appears uncut.
    n=[.3934,.5437,.974,1.561][idx%4]
    a=recording(3022,n,.017,.106,rate,391.,12980.,.009,.028).decay(.041)
    b=recording(307,.0716,.003,.111,rate*.813,3080.,11610.).to(-7.-colour)
    return layers(a.to(-1.),b,flick(idx+5,rate*.931).to(-2.)).to(0.)

def sequence(sides,at,pitch,length,seed=418,damping=.24):
    """An accelerating bank of contacts. Timer at is the attack half-way across the bank."""
    samples=round((length+.223)*R)
    o=np.zeros((samples,2),'f')
    rng=np.random.default_rng(seed)
    for k in range(sides):
        u=k/(sides-1)
        shape=.5+.5*np.cos(math.pi*(1.-u))
        height=math.sin(shape*math.pi)**.517
        pan=.88*(2.*shape-1.)
        velocity=.6+.4*np.cos(1.425*math.pi*u+.72)
        si=-18.+14.*height+float(rng.uniform(-2.85,1.53))
        a=move_key(3+k%17,.732+.75*shape,7800.).part(.0,.018).taper(.000247,.004)
        b=recording(7,2.2528,.003,.037,.611+.831*shape,720.,12219.).decay(.013)
        bell=ring(pitch+5.*shape,.142,.25,.017,.00082,.103,seed=seed+k).to(-6.25)
        sound=layers(a.to(-1.),b.to(-2.5),bell)
        gain0=.86*damping*velocity+.27
        sound.pan(pan).to(si).place(o,round((.037+u*length)*R))
    return Sound.of(o,round((.037+at*length)*R)).to(0.)
def keys2():
    times=json.loads((D/'revision.json').read_text('utf8'))
    x=np.zeros((round(.674*R),2),'f')
    for j,f in enumerate(times):
        r=.967+.181*math.cos(j*2.014)
        body=ring(66.373+2.807*math.cos(j*3.579),.093,.486,.0094,.00076,.211).to(-9.17)
        tap=move_key(j+3,r,8560)
        spring=move_key(16-j,1.212+.161*r,7230).level(-12.2).offset(.0106+.002*math.sin(1.347*j))
        strike=layers(tap,body,spring).pan(-.41+.024*j)
        strike.to(-1.-3.2*math.cos(j*.921)**2).place(x,round((f-times[0])*T))
    return chamber(Sound.of(x),-20.8,.26,.049).to(0.)

def picture(r):
    h=r.hit
    # The earpiece moment. Extend a gleam across the stereo base as two visual objects exchange roles.
    h(893,'Initials turn to rays',layers(lens(1.31,59,193).to(-.2),cinder(.72,918,.88,228).to(-7.23)),-17.32)
    h(901,'The illuminated edge appears',layers(low(47),silver(.551,.273).to(-4.4),onset(83,.54).to(-6.37)),-12.6)
    h(916,'Media Bot enters in pink',layers(flick(1,1.14),bead(81.,.031).to(-6.37)), -16.3,-.24)
    h(936,'The verb slides into the gap',breath(.863,641,.77,.297,.108,2562.), -19.2,.09)
    h(951,'The invitation line settles',layers(move_key(13,.91),ring(76.,.312,.471,.043,.0051,.03).to(-12.)), -19.41,.29)
    h(997,'The headline slips below the horizon',layers(velocity(64.,.341,.331,-.82),silver(.581,.138).mirror().to(-6.55)),-17.36)
    h(1017,'Type emerges from the light',layers(spring(1,.493).to(-3.2),glint(83,-2.5,4),low(47).to(-.7)), -12.59,-.13)
    h(1033,'Pass through the bowl of the letter',layers(velocity(53.,.393,.728,.73,1.).to(-.7),rush(.683,1.,.813,0).band(61.,1732.).to(-1.1)), -10.97)
    h(1044,'Camera clears the o',chamber(layers(leaf(0,1.72).to(-5.3),flick(17,.77),threads(71,.017,17).to(-9.38)),-16.21,.66,.118),-12.72,.116)
    h(1057,'Demo Day comes into register',layers(low(47),press_field(True).to(-.38)), -11.9)
    h(1075,'The date prints below the title',layers(ring(81.,.484,.411,.069,.00265,.043).to(-4.8),flick(8,1.124)), -15.743,.18)
    h(1127,'The paper edge crosses the picture',leaf(1,.786,-1.,.261), -14.94,-.274)
    h(1141,'Pull back to the full invitation',layers(velocity(52.,.412,.711,-.62,.63),leaf(6,1.04).to(-3.11)), -13.1)
    h(1151,'The greeting rises from the paper',layers(flick(11,.86),ring(74.,.22,.44,.037,.00132,.086).to(-6.5)), -17.)
    h(1166,'The button arrives underneath',layers(instrument(4,.59),nudge(280.,.147,.015,1.55).to(-3.25),low(47).to(-2.34)), -14.34)
    h(1181,'Step into the address line',layers(spring(2,.772),nudge(freq(57),.336,.018,1.12).to(-3.2),leaf(4,1.631).to(-7.2)), -11.62)
    names=['Mia','Theo','Nora','Izzy','Jack','Jules','Ana']
    keys=[71,76,78,81,83,86,88]
    # The same sequence can be followed by ear as well as by colour.
    for j,f in enumerate((1200,1235,1262,1281,1296,1309,1322)):
        name=names[j]
        tap=layers(rimnote(keys[j],.244).to(-5.17),instrument(j,.68+.101*j).to(-4.6),
             move_key(13+j,.973+.078*j,9300.).level(-.86),press_field(True).speed(.85+.062*j).to(-4.37))
        h(f,'The greeting changes to '+name,chamber(tap,-20.,.22,.044),-14.04+(j==0)*1.57,.175-.026*j)
        if j in (0,1,2,4):h(f-6,'Slide the address for '+name,leaf(1+j,1.44+.128*j,-.93,.083),-22.1,.19)
    h(1338,'The recipient rail drops away',layers(leaf(5,.688).mirror(),cinder(.353,511,.42,65).to(-7.2)),-16.47,.1)
    h(1351,'The first new copies unfold',layers(spring(3,.51),subkick(52.,.052,.096).to(-2.),breath(.742,17,-.53,.174,.19,3820.).to(-6.2)),-11.43)
    hiss=recording(1250,2.195,.634,.824,1.309,277.,6580.,.163,.117)
    hiss=hiss.mul(norm_pan(.69*np.sin(hiss.time*6.291)))
    h(1379,'Sheets sweep across the frame',layers(hiss,rollers(1.574).to(-3.74),sequence(21,.62,69.,.657,seed=433).to(-5.62)), -15.39)
    h(1392,'The surface rolls under the lens',layers(velocity(45.,.56,.646,.44,-.21),low(45).to(-3.42)),-12.37)
    h(1407,'The last row opens the space above',breath(.9,538,-.34,.372,.197,2286.), -17.32)
    h(1419,'One for every guest',layers(flick(12,1.386),ring(81.,.73,.18,.154,.009,.023).to(-7.51)), -15.71)
    h(1446,'The blue light crosses the copies',chamber(lens(.983,59,832),-14.73), -19.62)
    h(1487,'One invitation breaks from the group',layers(leaf(9,1.091,-.73,.26),rush(1.136,-.7,.1,1).to(-3.21)), -14.78,-.31)
    h(1504,'The invitation moves into the chat',layers(rush(.76,-.77,.27,0,True),leaf(1,1.038).to(-5.73),nudge(138.,.23,.061,.975).to(-2.21)), -13.72)
    h(1518,'The thumbnail takes its place',layers(press_field(True).speed(.903),rimnote(69.,.39).to(-3.46),instrument(6,.54).to(-4.26)), -12.66,-.28)
    h(1530,'The approval options open',layers(low(45).to(-1.54),flick(2,.69),recording(7,.25,.009,.059,.92,573,5276).to(-4.83)), -15.02,-.16)
    h(1549,'Move closer to the decision',breath(.824,235,.73,.291,.133,2174.),-16.24)
    h(1571,'Edit first highlights',layers(move_key(17,1.19,5330.),overtone(76,.135,.041,.59).to(-5.3)), -17.94,.127)
    h(1582,'Press Edit first',layers(press_field(),nudge(205.,.174,.011,1.441).to(-3.18),instrument(2,.53).to(-5.6)), -10.38,.118)
    h(1587,'Release Edit first',press_field(True),-13.31,.119)
    h(1595,'Slide to the message field',velocity(61.,.195,.332,-.81,.633,seed=191), -16.38)
    h(1603,'Launch Bot asks for the change',layers(bead(76.08,.026),flick(3,1.15).to(-6.2)),-17.55,-.5)
    h(1608,'Type the change to the button',keys2(),-12.573,-.134)
    h(1636,'The last period is typed',layers(flick(11,.918),spring(3,1.064).to(-7.1)), -16.48,.093)
    h(1668,'Press the second send arrow',layers(press_field().speed(.851),nudge(257.,.142,.011,1.581).to(-6.4)), -11.16,.562)
    h(1673,'The second send arrow releases',layers(press_field(True),ring(83.,.437,.25,.093,.00341,.054).to(-9.12)), -13.615,.525)
    h(1681,'The brief moves into the chat',layers(leaf(7,1.34),rush(1.338,-.54,.41,0).to(-1.5)), -16.1)

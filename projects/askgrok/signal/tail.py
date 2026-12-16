"""The silver brush has sixty-one edges. One, two and three miniature envelopes
leave it as chords before the send launches a full field of 1,200 timed grains."""
from studio import A,D,P,Q,guard
import sys
sys.path[:0]=[str(P),str(Q)]
from repertoire import *

def wing():
    # Sparkle made from the same 1,200 source cells as the lettering. The edge
    # rolls toward the camera then across the speakers as its address settles.
    duration=1.613
    delay=25./60.
    y=np.zeros((round(R*duration),2),'f')
    pins=np.fromfile(A/'inkpost.flt',offset=12,dtype='<f4').reshape((3,1200,4))
    rng=np.random.default_rng(814733)
    taps=[move_key(i,.786+.031*i,10500.).band(1900.+47.*i,13200.,3).part(.0,.017).taper(.00051,.003).to(-1.) for i in range(19)]
    for j in range(1200):
        ax,ay,_,arrive=pins[1,j].astype('f8')
        a=(-.25+(.5-.5*ax)*10.4-1.11*ay)/60.
        ht=pins[0,j,0]/117.
        t=np.clip(.022+a+.077+.032*ay,0.,.409)
        t+=.53*(.5+.5*ay)
        w=rng.uniform(-14.,2.)
        pan=np.clip(ax*.63+ay*.119,-.94,.94)
        k=taps[j%len(taps)]
        level=-3.6+7.13*np.cos(4.182*ax+.821*ay)
        k.pan(pan).level(w+level-10.).place(y,round(t*R))
        x=.913+.298*arrive+(1.35+.68*ay)*.041
        level=1.91*np.cos(11.71*ht*ay)
        k.pan(ht*.937).level(w+level-14.).place(y,round(x*R))
    out=Sound.of(y,round(R*delay)).band(712.,12981.).to(-.2)
    return chamber(out,-14.23,.651,.133,.0085,seed=182)
def flipping():
    # The angle of blade 30 is not the middle of the wipe. Measure the domain
    # in the physical coordinates of the button, then apply the same speed.
    z=np.zeros((round(.744*R),2),'f')
    for j,x in enumerate(np.linspace(-169.,169.,61)):
        t=(1723.4+.0634*abs(x-116.)-1717.)/60.
        u=j/60.
        d=1.-u
        hit=recording(7,.25,.006,.052,.74+1.*d,893.,12466.).decay(.009)
        focus=rimnote(55+21*d,.109).to(-5.136)
        a=layers(hit,move_key(13+j,.76+.556*d,9518.).to(-1.16),focus)
        a=a.pan(x/186.).to(-6.37+3.*math.cos(.172*j)**2+5.33*d)
        a.place(z,round(t*R))
    h=Sound.of(z,round((1733.-1717.)*T))
    return chamber(h.to(.0),-19.71,.258,.049)
def fourth(r):
    h=r.hit
    h(1691,'The message lifts out',layers(rush(1.11,.48,.61,1,True),leaf(6,1.371,-.511).to(-5.71)),-15.27,.09)
    h(1706,'The message comes into focus',chamber(layers(press_field(True),rimnote(76.,.174).to(-5.2)),-14.55,.337,.085),-14.64,.15)
    h(1716,'Blue becomes the ink',layers(bead(81.,.024),silver(.459,.111).to(-5.19)), -13.49,.304)
    h(1724,'The first blade turns',layers(spring(0,.989),nudge(280,.114,.009,1.581).to(-5.)), -14.88,.71)
    h(1733,'Sixty-one blades turn right to left',flipping(),-13.98)
    h(1739,'Sapphire crosses the button',layers(lens(.91,57.,211).to(-2.),breath(.711,814,-.82,.262,.074,4480.).to(-.77)), -15.36)
    h(1751,'The lettering comes through',layers(silver(.791,.072).to(-6.177),flick(15,1.02)), -16.17,-.41)
    h(1761,'The last blade falls into place',layers(press_field().speed(.756),spring(3,.543),ring(64.,.56,.248,.096,.002,.107).to(-5.84)), -12.06,-.274)
    h(1779,'Reveal the whole message',velocity(55.,.326,.483,.394,-.657,.017,218),-16.21)
    h(1790,'The name returns',layers(move_key(13,1.27),bead(76.13,.052).to(-4.22)), -15.94,.22)
    h(1805,'The button lets go',layers(low(50),leaf(4,1.34,.66).to(-4.07)),-14.8)
    h(1815,'You stays on the baseline',layers(flick(3,1.253),overtone(74,.154,.048,.213).to(-4.37)), -13.56,-.331)
    h(1829,'Make the call comes into focus',chamber(layers(onset(76,.354,.72,3),nudge(freq(50),.201,.029,1.194).to(-3.52)),-16.71,.554,.123), -15.76,.18)
    h(1863,'The blue selection opens',layers(press_field(),ring(69.,.12,.19,.021,.00089,.31).to(-9.45)), -17.11,-.335)
    h(1871,'Selection passes over You',recording(1864,.662,.106,.217,1.474,331.,6850.,.011,.03),-21.644,-.16)
    h(1877,'The third letter is selected',layers(flick(19,1.416),onset(83,.24,.21,2).to(-3.64)), -16.83,-.211)
    h(1895,'The word changes into the button',layers(velocity(56.,.274,.475,-.654,.815,.027,813),leaf(8,.752,-1.).to(-5.)), -16.08,-.133)
    h(1908,'The updated approval returns',layers(press_field().speed(.651),low(40),leaf(5,.823,.31).to(-7.12)), -11.94)
    h(1923,'The changed invite is ready',chamber(threads(71,.044,17),-13.71,.674,.116), -22.67,-.244)
    h(1951,'The cursor enters the shot',move_key(7,.962,7250.), -23.836,.5)
    h(1971,'Cut to the decision',layers(instrument(3,.53),flick(6,.648),nudge(126.,.173,.005,1.375).to(-4.12)), -16.65)
    h(2003,'The pointer enters Schedule it',press_field(True).speed(1.245), -20.968,-.251)
    h(2016,'The button settles under the pointer',ring(76.,.167,.215,.08,.0088,.014).mirror().offset(.027), -26.55,-.19)
    h(2024,'Press Schedule it',layers(press_field(),nudge(220.,.127,.014,1.216).to(-4.61),spring(3,.74).to(-4.72)), -9.163,-.17)
    h(2029,'The schedule button springs back',layers(press_field(True),move_key(21,1.032).to(-4.11)), -12.77,-.18)
    h(2036,'The approval card slides away',velocity(57.,.289,.336,.56,.236,.009,939),-16.32)
    h(2046,'Launch Bot confirms Thursday',chamber(layers(bead(79.,.084),ring(83.,.437,.126,.091,.00244,.058).to(-3.49),flick(5,1.088).to(-1.)), -13.524,.642,.131), -12.84,-.228)

def tick(n,key,rate):
    clock=recording(7,(.25,1.261,2.2516,3.2531,4.2646,5.2465)[n%6],.004,.081,rate,239.,8241.,.0017,.013)
    shell=ring(key,.156,.114,.024,.0021,.151,seed=711+n).to(-6.2)
    return layers(clock.decay(.0185).to(-2.87),move_key(n+9,.73*rate,9612.).to(-.784),
                  press_field(n%2==0).speed(.88*rate).level(-5.46),shell).to(0.)
def tail(r):
    h=r.hit
    h(2099,'The sentence falls out of focus',layers(velocity(48.,.378,.441,-.362,.221,.039,211),spring(2,.744).to(-9.364)), -16.77)
    h(2115,'The name of the day stays sharp',layers(flick(4,.782),rimnote(67.).to(-6.45)),-16.201,-.218)
    h(2128,'The first time appears',tick(0,79.,.814),-13.68,.27)
    for i,(f,name) in enumerate([(2144,'8:58'),(2159,'8:59'),(2174,'Ones'),(2177,'Tens'),(2180,'Nine')]):
        h(f,name+' on the morning clock',tick(i+1,[71,74,79,81,83][i],[.898,1.024,1.178,1.307,1.4][i]),
          [-13.94,-13.7,-14.25,-15.7,-12.7][i],.279-.054*i)
    h(2184,'The final zero settles',layers(low(40),instrument(4,.493).to(-3.56)), -14.11)
    h(2194,'The light breaks over the edge',chamber(layers(lens(1.646,64.,816),silver(.629,.268).to(-5.137)), -14.71,.937,.228), -14.72)
    h(2212,'The time clears the horizon',layers(threads(76,.013).mirror().to(-2.212),leaf(5,1.246).to(-1.3)), -17.325,.147)
    h(2227,'The edge becomes a fold',layers(leaf(9,1.102,-1.,.23),sail(0).speed(.864).band(153.,4217.).to(-2.45),spring(3,.593).to(-6.2)), -13.28)
    h(2241,'One envelope seals',layers(press_field().speed(.792),nudge(223.,.095,.015,1.56).to(-5.2),leaf(0,1.353).to(-2.)), -12.733)
    h(2250,'The leading edge releases',layers(spring(1,.82),silver(.542,.144).to(-9.64),onset(83,.46,.761,7).to(-4.46)), -12.54,.333)
    h(2263,'The fan of letters sweeps to the right',layers(rush(1.11,.92,.72,0).band(158.,5315.),leaf(7,1.148).to(-5.723)), -15.4,.221)
    h(2275,'Twelve hundred letters in flight',wing(), -15.08)
    h(2285,'The nearest row passes the lens',layers(velocity(48.,.466,.507,-.711,-.334,.022,722),low(40).to(-5.64)),-13.498,-.164)
    h(2307,'The last columns close up',layers(rollers(1.969).band(360.,4384.),leaf(2,1.772,.67).to(-6.17)), -17.04,.137)
    for j,f in enumerate((2316,2322,2327,2333)):
        u=[67,71,74,76][j]
        h(f,'The ink closes on digit %d'%(j+1),layers(tick(j,u,.853+.114*j),rimnote(u,.211).to(-8.1)), -16.32+1.527*(j==3),-.53+.324*j)
    h(2349,'The number moves to the start of the line',layers(rush(.964,-.688,.492,1,True).band(166.,5790),breath(.811,103,-.77,.319,.121,2969.).to(-1.263)), -14.06,-.143)
    h(2363,'The invitations line resolves',flick(13,1.122), -16.43,.081)
    h(2371,'Sent becomes sharp',layers(bead(79.05,.044),press_field(True).to(-2.61),glint(86,-7.123,3)), -14.26,.396)
    h(2407,'The last light recedes',lens(.928,59.,31).band(711.,6119.).decay(.097), -20.174)
    h(2419,'Cut back to the three teammates',layers(spring(0,.772),low(40),silver(.706,.137).to(-6.13)), -10.52)
    h(2429,'Pull back from the profiles',layers(velocity(55.,.238,.484,-.411,.342,.019,239),cinder(.31,818,-.39,28).to(-6.11)),-15.33)
    h(2440,'The first words arrive',layers(instrument(7,.868),move_key(2,1.147)), -17.605,-.361)
    h(2449,'The team fits in the line',layers(flick(7,.933),overtone(79,.243,.059,.11).to(-5.964)), -13.41,-.134)
    h(2463,'The words one chat settle',layers(flick(9,1.383),ring(83.,.329,.318,.041,.00237,.063).to(-8.49)), -16.8,.397)
    h(2515,'The two profiles recede',layers(cinder(.309,2561,-.48,30),breath(.39,241,-.69,.184,.073,4931.).to(-4.1)), -20.39)
    h(2527,'The center profile turns to silver',layers(rush(1.18,-.828,.772,0).band(172.,3716.),leaf(2,1.524).to(-6.72)), -15.42)
    h(2535,'The last reflection leaves the mark',layers(silver(.692,.137),glint(83,-2.14,3),onset(71,.164,.298,5).to(-4.733)), -15.274,-.31)
    h(2549,'Grok in black ink',chamber(onset(76,.294,.127,2),-19.,.364,.086), -15.546,-.094)
    h(2560,'Bot in black ink',layers(ring(83.,.634,.269,.176,.0033,.049).to(-5.84),flick(6,1.15)), -14.35,.258)
    # A quiet, decaying version of the opening motif under the last musical cadence.
    glass=layers(ring(64.,1.532,.196,.33,.0016,.023).to(-2.47),
                 ring(71.,1.374,.248,.286,.0034,.018).offset(.034).pan(-.24).to(-4.54),
                 ring(76.,1.314,.33,.272,.009,.019).offset(.058).pan(.245).to(-6.71),
                 subkick(44.1,.035,.149).to(-1.43),instrument(1,.616).to(-4.6))
    h(2588,'The Grok Bot lockup holds',chamber(glass,-10.846,1.12,.277,.011,1131),-13.633)

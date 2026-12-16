"""Source editorial and sound design. All screen transients use the edit's event clock."""
from mix import *
import state
LENGTH=2640
def bed(m):
    m.cue(0.,'The first eight piano bars give way to the string figures','climb.mp3',194.008,14.162,-4.1,
        fade=(.057,.398),shape=[(0.,-2.),(.32,.43),(4.5,-.88),(6.2,-2.14),(7.81,-2.7),(8.2,-.91),(8.793,-1.03),(8.896,-1.92),(9.071,-1.),(9.23,-.81),
        (10.29,-3.11),(11.3,-1.23),(11.64,.18),(13.59,-.84),(14.16,-1.23)],role='music')
    m.cue(13.733,'The orchestral rise and the release into silence','climb.mp3',281.7413333333,31.,-3.1,
        fade=(.37,.77),shape=[(.0,-1.17),(.59,-1.8),(1.72,-3.84),(2.252,-4.531),(2.338,-4.23),(2.609,-1.67),(3.1,-.44),(3.741,-.39),(3.87,-1.721),(4.113,-1.21),(4.36,-.323),(5.481,-.284),(6.05,-.27),(6.187,-2.14),(6.356,-1.66),(6.613,-.63),(6.77,-.21),
        (8.095,-.69),(8.396,-1.97),(8.734,-1.48),(9.027,-.75),(10.73,-1.8),(11.267,-1.),(11.449,-3.6),(11.907,-1.7),(12.267,-.7),(13.547,-2.),
        (14.077,-.4),(15.017,0.),(16.227,-1.37),(16.887,-.52),(19.267,-.15),(22.0,-.8),
        (23.17,-2.28),(24.65,.91),(29.3,-.88),(30.21,-4.)],role='music')
def click(m,frame,what,volume=-12.3,pan=0.,speed=1.,kind='click_001'):
    m.cue(frame/60.,what,kind+'.ogg',0.,.28,volume,speed=speed,pan=pan,fade=(.00028,.008))
def opening(m):
    m.cue(.0,'Distant street bed below the roofs','traffic.mp3',.75,3.8,-19.5,speed=1.14,
          hp=76,lp=1941,fade=(.015,.892),pan=(.22,-.13))
    m.cue(.135,'Climb past the edge of a tower','flyby.mp3',1.291,2.13,-13.7,.54,1.52,
          hp=57,lp=4641,fade=(.31,.64),pan=(-.52,.49))
    m.cue(.138,'Initial sweep across the skyline','tube.mp3',.0,.689,-13.54,.346,.792,
          hp=89,lp=5712,pan=(-.37,.11))
    m.cue(.304,'Roof glint','glass_001.ogg',.0,.279,-21.76,.0,.61,
          hp=542,lp=12440,fade=(.0003,.068),pan=.19)
    m.cue(.984,'Split the skyline at the seam','slide.mp3',4.727,.509,-12.18,.103,.773,
          hp=163,lp=6506,fade=(.047,.098),pan=(-.29,.17))
    m.cue(1.316,'The drive starts','cine.mp3',1.52,1.441,-17.4,.258,1.138,
          hp=119,lp=6860,fade=(.102,.297),pan=(-.47,.31))
    for cycle in [0,1]:
        event=1.684 if cycle==0 else 3.643
        m.cue(event,'Air displaced by the leaves '+str(cycle+1),'wash.mp3',.025,.698,-16.51,
              .327,.811+cycle*.217,hp=81,lp=3428,pan=(-.38,.31)if not cycle else(.26,-.42))
        for i in range(6):
            # Strike the key on the mechanical stop for the middle row.
            strike=(1.145+.0635*i+.072+.517+.067) if cycle==0 else (3.149+.047*i+.037+.405+.059)
            pan=(i/5.-.5)*(.964 if cycle==0 else -.992)
            vol=(-17.81 if i in (0,5) else -21.52)+.51*sin(4.21*i)
            rate=.693+.093*(i%3)+cycle*.118
            m.cue(strike,'Time board contact '+str(cycle+1)+'.'+str(i+1),'key.mp3',
                  .146,.273,vol,.066,rate,hp=202,lp=6934,fade=(.024,.061),pan=pan)
        end=2.131 if cycle==0 else 3.98
        m.cue(end,'Stop bar '+str(cycle+1),'space.mp3',.042,.503,-13.17,.114,.727+.114*cycle,
              hp=94,lp=5901,pan=.32 if not cycle else -.21)
    m.cue(2.539,'The clock advances','clock.mp3',.061,.57,-15.07,.21,.797,
          hp=129,lp=6131,pan=-.16)
    m.cue(3.21,'Engage the return','slide.mp3',18.063,.965,-13.7,.323,1.12,
          hp=92,lp=4865,fade=(.142,.238),pan=(.37,-.31))
    m.cue(4.674,'The point lights up','glass_004.ogg',0.,.577,-18.68,.0,1.069,hp=534,
          lp=13310,fade=(.001,.052),pan=.336)
    m.cue(5.382,'The point fills the lens','wash.mp3',0.,.802,-14.58,.35,.519,
          hp=41,lp=4983,pan=(.33,.036),reverse=True)
    m.cue(5.708,'The point becomes a star','tube.mp3',0.,.799,-13.77,.346,1.037,
          hp=95,lp=7182,pan=(-.321,.427))
    m.cue(5.994,'The desktop mark finds focus','clock.mp3',5.04,.498,-16.44,.228,1.124,
          hp=132,lp=8037,pan=-.02)
    click(m,405,'Open Stellarium',-12.31,-.27,.85)
    m.cue(7.121,'The moon on the icon admits the daylight sky','flyby.mp3',1.029,2.47,-17.12,.582,1.66,
          hp=81,lp=4796,fade=(.313,.669),pan=(-.22,.16))
def screen(m):
    m.cue(7.68,'The image opens into the instrument','traffic.mp3',6.82,8.48,-25.9,
        speed=.777,hp=47,lp=1163,fade=(.92,1.35),pan=(.26,-.12))
    m.cue(8.27,'Catch the cursor at the far left','tube.mp3',.01,.71,-15.65,.338,1.23,
        hp=151,lp=5698,fade=(.153,.144),pan=(.53,-.68))
    click(m,state.SHOW,'Open the Date/time window',-10.59,-.27,.91)
    m.cue(8.92,'Bezel release','winder.mp3',.213,.26,-15.23,.066,.78,
        hp=314,lp=7023,fade=(.013,.071),pan=.04)
    m.cue(9.26,'Pull focus from window to year','wash.mp3',0.,.71,-17.2,.36,.83,
        hp=134,lp=2735,pan=(-.26,.45))
    click(m,state.YEAR1,'Roll back one year',-11.04,-.23,.84)
    m.cue(state.YEAR1/60.,'Year escapement','clock.mp3',.066,.527,-17.13,.205,1.23,
        hp=188,lp=7362,pan=-.11)
    click(m,state.YEAR2,'Set April 8, 2024',-9.932,-.1,.71)
    m.cue(state.YEAR2/60.,'Release the shape of the new year','clock.mp3',.062,.479,-14.21,.209,.788,
        hp=131,lp=8156,pan=.03)
    m.cue(11.32,'Lens elements swing forward','tube.mp3',.0,.8,-12.85,.342,.52,
        hp=53,lp=5733,pan=(-.36,.41))
    click(m,state.HIDE,'Dismiss the dialog with F5',-19.85,.0,1.01,'click_004')
    m.cue(11.58,'The counter catches a ray','glass_004.ogg',0.,.452,-15.23,.0,.733,hp=312,
        lp=12642,fade=(.001,.07),pan=-.18)
    m.cue(11.638,'Iris lock','winder.mp3',1.58,.44,-12.38,.22,.711,hp=172,lp=5823,
        fade=(.03,.095),pan=.23)
    m.cue(12.81,'Break through the zero','wash.mp3',.0,.821,-13.1,.387,.58,
        hp=72,lp=5283,pan=(.38,-.16))
    m.cue(13.78,'Pan down the monitor','flyby.mp3',2.263,1.51,-18.54,.742,1.49,
        hp=100,lp=2510,pan=(-.4,.51),fade=(.28,.39))
    m.cue(14.98,'The camera follows the time control','tube.mp3',.03,.736,-15.2,.326,1.07,
        hp=132,lp=5583,pan=(.55,.03))
    for j,f in enumerate(state.UP):
        click(m,f,['Increase time speed to 10 times','Increase time speed to 100 times'][j],
              -11.27+j*.861,.17-j*.12,.97+.13*j)
        m.cue(f/60.,'Escapement step '+str(j+1),'winder.mp3',.217,.39,-14.41+.36*j,.066,.773+.107*j,
              hp=183,lp=7711,pan=.07)
    click(m,state.NORMAL,'K restores normal time during totality',-17.41,-.04,.84,'tick_004')
    for j,f in enumerate(state.DOWN):
        click(m,f,('Pause','Reverse to real time','Reverse to 10 times','Reverse to 100 times','Reverse to 1000 times')[j],
              -13.1+.44*j,-.23+.055*j,.89+.098*j)
def speed(m):
    m.cue(16.233,'Release of the optical bank','slide.mp3',17.84,1.3,-12.49,.387,1.19,
          hp=93,lp=7631,fade=(.188,.117),pan=(.22,-.29))
    m.cue(16.474,'The image starts running','cine.mp3',1.714,2.227,-15.86,.728,1.474,
          hp=138,lp=5901,fade=(.072,.454),pan=(.31,-.42))
    m.cue(16.684,'Sun in the first filter','glass_001.ogg',0.,.279,-16.73,.0,.54,
          hp=353,lp=8381,fade=(.002,.066),pan=.33)
    m.cue(17.224,'Rack through twenty-three images','tube.mp3',.01,.724,-12.93,.305,.64,
          hp=73,lp=6432,pan=(.56,-.44))
    m.cue(17.639,'Twenty-three minutes lock into register','space.mp3',.04,.529,-10.93,.116,.796,
          hp=82,lp=5101,pan=-.16)
    m.cue(18.64,'One sweep of the filter','flyby.mp3',.676,2.506,-16.76,1.046,1.18,
          hp=84,lp=2904,fade=(.291,.29),pan=(-.26,.416))
    m.cue(19.29,'The edge of the Sun crosses the text','wash.mp3',.0,.77,-14.22,.377,.787,
          hp=146,lp=7357,pan=(.64,-.33))
    m.cue(19.973,'Fourteen seconds come into view','slide.mp3',27.751,1.326,-14.4,1.099,1.346,
          hp=135,lp=6710,fade=(.317,.086),pan=(.23,-.33))
    m.cue(19.973,'Lock the short exposure','clock.mp3',.056,.411,-12.27,.215,.848,
          hp=162,lp=7317,fade=(.017,.082),pan=.182)
    m.cue(20.815,'A final tick','clock.mp3',5.04,.498,-16.78,.228,.84,hp=143,lp=5417,pan=.15)
def projection(m):
    m.cue(21.294,'Advance into the numeral','tube.mp3',.01,.71,-14.28,.349,1.24,
        hp=113,lp=6731,pan=(-.42,.24))
    m.cue(21.831,'The first holes open','slide.mp3',17.91,1.081,-14.96,.307,.973,
        hp=244,lp=7662,fade=(.211,.141),pan=(.37,-.25))
    m.cue(22.193,'The print runs down the 4','cine.mp3',.67,1.477,-16.32,.741,1.29,
        hp=181,lp=5478,fade=(.247,.372),pan=(-.17,.23))
    for j in range(3):
        m.cue(22.113+.127*j,'Aperture strike '+str(j+1),'winder.mp3',.212,.221,
            -15.91-.51*j,.068,.912-.123*j,hp=232,lp=8342,fade=(.013,.071),pan=-.11+.13*j)
    m.cue(23.207,'The shaft clears the opening','glass_001.ogg',0.,.253,-17.91,.191,.657,
        hp=407,lp=9423,reverse=True,pan=(.05,-.28),fade=(.151,.048))
    m.cue(23.207,'The aperture fills the gate','wash.mp3',0.,.767,-15.67,.311,.686,
        hp=91,lp=5784,pan=(.39,.017),fade=(.147,.265))
    m.cue(23.813,'Track the beam across the room','flyby.mp3',1.646,3.713,-14.69,1.077,1.416,
        hp=44,lp=3753,pan=(-.68,.73),fade=(.58,1.14))
    m.cue(24.162,'Overtake the shadow','tube.mp3',.016,.751,-14.46,.337,.7,
        hp=89,lp=6834,pan=(-.44,.38))
def coda(m):
    m.cue(33.639,'Return to the desktop','wash.mp3',.0,.719,-18.54,.397,.718,
        hp=89,lp=4753,pan=(-.26,.41),fade=(.162,.237))
    m.cue(34.062,'Reach the reverse control','tube.mp3',.02,.715,-16.13,.321,1.139,
        hp=147,lp=5962,pan=(.34,-.31))
    for j,f in enumerate(state.DOWN):
        m.cue(f/60.,'Return gear '+str(j+1),'winder.mp3',.214,.196,-19.52+.46*j,
            .071,1.11-.083*j,hp=186,lp=7017,pan=-.267+.038*j,fade=(.012,.037))
    m.cue(35.522,'Time rolls back','cine.mp3',1.33,1.639,-15.58,.657,1.272,
        hp=158,lp=3891,pan=(-.24,.08),fade=(.263,.29),reverse=True)
    m.cue(35.973,'Follow the arrow out','slide.mp3',.65,1.121,-14.53,.614,.981,
        hp=93,lp=4183,fade=(.168,.306),pan=(-.32,.19),reverse=True)
    m.cue(36.224,'The second triangle separates','space.mp3',.042,.503,-13.1,.114,.664,
        hp=111,lp=4349,pan=.19)
    m.cue(36.736,'Swing over the caps','flyby.mp3',1.483,2.911,-15.8,1.109,1.489,
        hp=79,lp=6307,pan=(-.43,.563),fade=(.21,.64))
    m.cue(36.953,'The sign swings back into view','wash.mp3',.01,.692,-12.86,.373,.739,
        hp=63,lp=5367,pan=(.53,-.24))
    m.cue(37.252,'First bank in place','clock.mp3',.063,.493,-15.32,.21,.537,
        hp=93,lp=5438,pan=.12)
    m.cue(37.21,'Traffic below the sign','traffic.mp3',2.583,6.17,-20.3,1.123,.932,
        hp=83,lp=2681,pan=(.17,-.28),fade=(.51,1.25))
    for j,t in enumerate((38.626,40.695)):
        m.cue(t,'Turn the bank '+str(j+1),'tube.mp3',.013,.751,-14.16-.62*j,.331,.763-.121*j,
            hp=93,lp=6593,pan=(.48,-.41) if j==0 else (-.4,.51))
        m.cue(t,'Concealed drive '+str(j+1),'cine.mp3',1.172,1.28,-17.25-.77*j,.68,1.16+.19*j,
            hp=113,lp=4663,fade=(.237,.322),pan=(.21,-.19))
        for i in range(5):
            lane=i/4.-.5
            strike=(38.893-.345*lane)if j==0 else (40.992+.431*lane)
            m.cue(strike,'Sign stop '+str(j+1)+'.'+str(i+1),'key.mp3',.147,.247,
                -19.48-1.6*abs(lane),.063,.657+.216*sin(i*3.47+.96*j),hp=139,lp=5998,
                fade=(.012,.058),pan=.94*lane)
    m.cue(39.451,'Daylight at the last letter','glass_001.ogg',.0,.253,-23.87,.0,.842,
        hp=342,lp=6783,fade=(.001,.101),pan=.31)
    m.cue(41.173,'The sign locks','space.mp3',.042,.503,-14.46,.114,.612,hp=67,lp=5211,
        fade=(.019,.127),pan=.16)
    m.cue(42.473,'The glint crosses the name','glass_001.ogg',.0,.278,-25.17,.264,.441,
        hp=611,lp=5931,fade=(.247,.054),pan=(.381,-.417),reverse=True)
    m.cue(42.473,'One star remains','glass_004.ogg',0.,.603,-19.21,.0,.78,hp=436,lp=8112,
        fade=(.001,.181),pan=-.303)
def build():
    m=Mix(LENGTH)
    bed(m);opening(m);screen(m);speed(m);projection(m);air(m,state.CONTACT,state.LAST_BEAD);coda(m)
    return m
def score(key,begin=0,end=LENGTH):
    m=build()
    excerpt=Mix(end-begin)
    excerpt.sum[:]=m.sum[begin*800:end*800]
    for spec in m.rows:
        data=spec.copy()
        data['frame']-=begin
        data['timeline_sample']-=begin*800
        if data['frame']<end-begin and data['timeline_sample']+data['duration_s']/data['rate']*R>0:
            excerpt.rows.append(data)
    dest=C/(key+'-mix.wav')
    excerpt.finish(dest,V/(key+'-cues.json'),edges=(.033,.32 if end==LENGTH else .058))
    return dest
if __name__=='__main__':score('s2')

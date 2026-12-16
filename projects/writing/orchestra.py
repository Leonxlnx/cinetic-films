"""An 80 BPM cut. Each of the three rests is picked up by the same pitched voice."""
from score import *
LENGTH=2610
def music(m):
    # The source phase is 4.395 ms. Each subsequent splice lands on that grid.
    name='lfm5.mp3'
    m.cue(0.,'Waiting TTTT · the first six seconds',name,.0,6.011,-5.7,fade=(.0007,.008),role='music',
          shape=[(.0,-1.),(.804,-.6),(.89,-2.5),(1.44,-2.),(2.35,.0),(3.8,.0),(4.36,-.87),(5.4,.0)])
    m.cue(6.,'The hats continue under Notes',name,12.0044,17.989,-4.3,fade=(.0023,.051),role='music',
          shape=[(.0,-.8),(1.22,-.3),(2.6,.0),(4.33,.0),(4.46,-2.3),(4.69,-.38),(7.5,-.9),(8.64,-1.7),(9.,-3.1),(9.46,-1.41),(10.12,.0),(11.3,-1.1),(11.8,.0),(17.9,.0)])
    m.cue(24.,'A longer synth phrase for three short answers',name,102.0044,11.994,-4.25,fade=(.0032,.046),role='music',
          shape=[(.0,-.36),(1.8,-.81),(3.3,-1.53),(4.48,-1.2),(5.02,-1.83),(5.93,-1.81),(6.28,-.35),(7.85,.0),(8.8,.0),(10.96,-1.2),(11.94,-4.7)])
    m.cue(36.,'The ending of Waiting TTTT',name,168.0044,6.995,-6.47,fade=(.0011,.081),role='music',
          shape=[(.0,.0),(1.6,-.81),(2.83,-1.4),(4.1,.0),(5.5,.0),(6.3,-.61)])
def click(m,t,label,pan,level=-8.47):
    m.cue(t,label+' · release','mouse.mp3',.038,.338,level,.2079,1.,hp=176,lp=13410,pan=pan,fade=(.011,.032))
def launch(m):
    c=m.cue
    c(.058,'A line winds up','click.mp3',.117,.337,-11.03,.0535,.927,hp=161,lp=8112,pan=-.08,fade=(.011,.039))
    c(.544,'First optical pass','ink.wav',.083,.834,-15.7,.333,.63,hp=97,lp=6141,pan=(.37,-.31))
    c(.716,'Spill from the O','turn.mp3',.017,.584,-14.5,.2166,.652,hp=203,lp=4541,pan=(.1,-.28))
    for j in range(3):point(m,.9375+.1875*j,j,.155+.088*j,-9.41,1.,'A moment of hesitation')
    c(1.784,'Back to the line','write.mp3',.235,1.05,-19.2,.093,1.56,hp=450,lp=9523,pan=(-.372,.38),fade=(.056,.129))
    c(2.2,'The dots drop a line','cap.mp3',2.24,.273,-13.1,.0511,.66,hp=182,lp=6780,pan=.35)
    c(2.742,'Backward ink rush','turn.mp3',0.,.61,-12.47,.375,.63,hp=68,lp=6425,pan=(.625,-.519),reverse=True)
    c(2.859,'Negative relief','ink.wav',.087,.828,-18.34,.384,.707,hp=77,lp=4805,pan=(.48,-.41))
    c(3.,'Face of back','press.wav',0.,.73,-14.61,.024,.944,hp=32,pan=-.168)
    c(3.691,'Reversing the marker','click.mp3',1.081,.336,-15.9,.1879,1.01,hp=305,lp=5744,pan=.086)
    c(4.361,'Forward paper rush','turn.mp3',.017,.574,-13.47,.2166,.734,hp=103,lp=6956,pan=(-.661,.574))
    c(4.432,'Positive relief','ink.wav',.082,.783,-17.28,.411,.78,hp=52,lp=4840,pan=(-.41,.4),reverse=True)
    c(4.657,'Face of forth','press.wav',0.,.73,-15.74,.024,1.,hp=44,pan=.168)
    c(5.688,'A phrase in the page','lead.mp3',2.045,.825,-17.2,.2546,1.38,hp=156,lp=6422,pan=(.32,-.24))
    c(6.137,'First screening · slate','clap.mp3',.314,.579,-12.76,.0691,.645,hp=138,lp=5510,fade=(.017,.172),pan=.0)
def controls(m):
    c=m.cue
    c(7.5,'Selection begins','mouse.mp3',.057,.115,-11.83,.0443,1.,hp=141,lp=11121,pan=-.09,fade=(.003,.022))
    c(8.147,'The text selection travels up','write.mp3',1.036,1.764,-22.94,.691,1.318,hp=241,lp=4902,pan=(.12,-.406),reverse=True,fade=(.26,.221))
    c(8.917,'Selection ends','mouse.mp3',.196,.197,-10.71,.0499,1.,hp=155,lp=12721,pan=-.308,fade=(.003,.036))
    point(m,9.033,1,-.314,-15.86,1.987,'Writing Tools indicator')
    click(m,10.5,'Writing Tools',-.137)
    c(10.633,'Menu pressure','press.wav',.0,.481,-18.92,.025,1.55,hp=124,lp=2864,pan=.072)
    c(11.947,'Reading down the choices','lead.mp3',.297,.697,-22.49,.104,.752,hp=363,lp=5890,pan=(-.16,.128))
    c(12.354,'Key Points takes focus','cap.mp3',2.248,.327,-17.98,.0431,1.206,hp=422,lp=7698,pan=.08)
    click(m,15.,'Key Points',.083,-8.13)
    c(917/60.,'Key Points · middle of three contacts','triplet.wav',0.,.96,-15.82,.53175,1.,hp=175,lp=8050,pan=(.094,-.177))
    c(15.54,'Into the three dots','press.wav',.003,.696,-16.81,.023,.8,hp=40)
    c(15.94,'Bars open to the actual lines','turn.mp3',0.,.593,-15.12,.2336,.93,hp=150,lp=8232,pan=.12)
    c(16.528,'The note sweeps in','write.mp3',.849,1.431,-16.77,.485,1.49,hp=480,lp=8470,pan=(-.35,.398),fade=(.047,.139))
def settling(m):
    c=m.cue
    for j in range(3):
        c(26.984+.25*j,'Paper gathering '+str(j+1),'turn.mp3',0.,.597,-16.41-j*.26,.367,.877+.115*j,hp=250,lp=6021,pan=(.31,-.27),reverse=True)
    c(27.865,'Triplet expansion','ink.wav',.109,.794,-18.38,.354,.676,hp=108,lp=2707,pan=(-.26,.234))
    for j,(letter,when)in enumerate([('d',29.25),('P',29.625),('B',30.)]):
        c(when-.487,'A dot enters '+letter,'cap.mp3',2.235,.328,-17.9,.0561,1.03+j*.16,hp=440,lp=7800,pan=.26-.23*j)
        point(m,when,[0,1,3][j],-.25,-9.48,1.,'Bullet '+str(j+1)+' settles')
        c(when,'Paper under the bullet','press.wav',.006,.41,-21.5,.018,1.+.11*j,hp=77,lp=2820,pan=-.119)
    c(31.227,'Returning to Notes','turn.mp3',.01,.578,-16.517,.2236,.59,hp=57,lp=4391,pan=(-.305,.23))
    c(31.683,'First screening · slate returns','clap.mp3',2.602,.528,-14.7,.0793,.615,hp=94,lp=4860,pan=.08,fade=(.012,.094))
    c(33.663,'Read all three','lead.mp3',1.031,.682,-22.,.318,1.19,hp=212,lp=5918,pan=(.46,-.21),fade=(.066,.093))
    c(34.174,'Only the points remain','turn.mp3',.0,.614,-16.14,.381,.87,hp=280,lp=4873,pan=(.34,-.24),reverse=True)
    c(34.768,'Three into one line','ink.wav',.06,1.164,-20.71,.403,.723,hp=69,lp=4881,pan=(-.35,.154))
    # The first full stop becomes the dot on an i. It picks up the
    # same three eighth notes that put each bullet in the margin.
    for j,word in enumerate(['Right.','point','the final stop']):
        point(m,[35.8125,36.1875,36.5625][j],[0,1,3][j],[-.263,.08,.28][j],-11.06,1.,'The dot in '+word)
    c(36.378,'Pencil catches the last word','write.mp3',2.139,.619,-21.44,.247,1.53,hp=473,lp=5521,pan=(-.18,.27))
    c(38.453,'Set the type','cap.mp3',2.252,.34,-15.2,.0391,.844,hp=131,lp=6773,pan=.15)
    c(38.824,'A last optical pass','ink.wav',.083,.848,-19.72,.44,.84,hp=81,lp=4570,pan=(.29,-.398),reverse=True)
    c(39.321,'Writing Tools in place','click.mp3',1.947,.355,-16.31,.2325,.936,hp=192,lp=6920,pan=-.023,fade=(.011,.046))
    point(m,39.617,3,.123,-15.17,.50,'The i in Intelligence')
    c(41.988,'The pen closes','cap.mp3',2.214,.47,-17.18,.0771,.668,hp=260,lp=7674,pan=.08)
def build():
    m=Mix(LENGTH)
    music(m)
    launch(m)
    controls(m)
    flex(m,17.25)
    settling(m)
    return m
def score(key):
    voice()
    m=build()
    wave=C/(key+'-mix.wav')
    m.finish(wave,V/(key+'-cues.json'),edges=(.0015,.133))
    return wave
if __name__=='__main__':score(sys.argv[1] if len(sys.argv)>1 else 'a1')


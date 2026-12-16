"""One repeated phrase on tuned plucks binds three very different posters."""
from score import *
from coda import reprise,finish_line
from timing import LENGTH,BREAK,TYPE,PRESS,RANK,ORDER_IN,ANSWER,EXPORT,LIFT,OPEN,ARRIVAL,CHOOSE,REPRISE,FLIP,TITLE
from timing import INPUT_NOTES,ORDER_NOTES,REPLY_NOTES,PRINT_NOTES
# These two recordings include a quiet mechanical pre-travel.
# Place the actual transients on the down and up frames. Both raw files
# are at 44.1 kHz. Score.take accounts for pitch and output sample rate.
PRESS_SOUND=659./44100.
RELEASE_SOUND=1166./44100.
def band(s,alternate=False):
    levels=[
        (.0,-5.7),(.231,-4.47),(.766,-4.27),(.914,-7.72),(1.173,-5.26),
        (1.72,-4.26),(2.236,-4.936),(2.841,-8.6),(3.045,-7.17),(3.368,-4.85),
        (3.536,-7.37),(3.787,-4.68),(4.36,-5.31),(4.748,-4.36),(5.239,-4.69),
        (5.553,-4.76),(5.952,-9.43),(6.118,-8.16),(6.586,-5.69),(6.91,-4.881),
        (7.191,-4.92),(7.91,-6.122),(8.192,-7.6),(8.64,-4.98),(10.,-5.17)]
    if alternate:
        s.music_at(21.33,.0,s.seconds,levels,fi=.066,fo=.321,file='samba.mp3')
    else:
        levels+= [
          (10.384,-5.41),(10.67,-4.75),(10.973,-7.176),(11.366,-5.54),(12.391,-5.147),
          (13.103,-5.392),(13.672,-4.883),(14.253,-6.018),(14.598,-10.61),(14.756,-9.41),
          (14.947,-6.113),(15.257,-5.71),(16.292,-4.738),(16.883,-5.21),(17.196,-6.16),
          (17.739,-4.797),(18.196,-4.894),(18.731,-5.646),(19.412,-4.12),(20.01,-4.88),
          (20.88,-4.63),(21.104,-3.702),(22.594,-3.813),(23.43,-4.487),(24.14,-5.537),
          (24.429,-9.18),(24.616,-8.591),(24.92,-5.719),(25.114,-4.134),
          (25.369,-5.093),(25.768,-4.662),(26.173,-5.481),(26.418,-9.6),(26.592,-8.92),
          (26.903,-5.899),(27.324,-4.639),(27.733,-5.723),(28.123,-5.816),(28.59,-5.67),
          (29.314,-4.746),(29.842,-4.039),(30.435,-4.616),(30.889,-6.024),(31.379,-4.517),
          (32.231,-3.962),(33.411,-4.27),(34.317,-4.31),(34.647,-7.12),(34.813,-8.87),
          (34.941,-6.45),(35.471,-4.14),(35.949,-5.672),(36.19,-7.681),
          (36.478,-5.497),(37.03,-4.91),(37.71,-5.271),(38.11,-5.828),(38.611,-4.21),
          (39.014,-3.713),(39.477,-5.296),(39.936,-5.031),(40.313,-5.119),(40.871,-4.52),
          (41.39,-3.983),(41.906,-3.743),(42.312,-6.241),(42.746,-5.196),(43.32,-3.017),
          (44.092,-2.16),(45.2,-2.639)]
        s.music_at(137.884,.0,s.seconds,levels,fi=.061,fo=1.051 if s.seconds>42. else .338)
def tuning(s):
    hit=s.take
    hit('bong_001',.072,'Loop starts on C',-27.,.002,rate=131./234.,pan=-.31,hp=61,lp=2014,room=-17.4)
    for i,(time,hz) in enumerate(((.068,523.25),(.267,783.99),(.464,1046.5))):
        hit('pluck_001',time,'Along the two counters '+str(i+1),-26.4-.7*i,.002,
            rate=hz/1320.,pan=(-.526,.49,-.13)[i],hp=198,lp=7941,room=-13.7)
    hit('cloth3',.642,'The word pulls out under the loops',-27.8,.169,.045,.367,.729,-.27,57,4782,.041,.107,True)
    hit('impactSoft_heavy_001',.869,'The first poster opens',-23.9,.004,rate=.762,pan=.0,hp=47,lp=1769,room=-21.8)
    hit('impactPlank_medium_004',.885,'Loft runs onto the rule',-28.6,.003,.0,.302,.869,.41,264,8414,.0005,.186)
    hit('tick_002',1.281,'First echo',-33.,rate=.921,pan=.328,hp=310,lp=8847)
    hit('pluck_001',1.669,'Loop answers on the minor third',-28.1,.002,rate=622.25/1320.,pan=.19,hp=184,lp=5348,room=-14.4)
    hit('glass_005',1.872,'A glint over the F',-32.2,.001,rate=1046.5/2194.,pan=.342,hp=195,lp=7983)
    hit('pluck_001',2.467,'One more turn under the last O',-28.3,.002,rate=523.25/1320.,pan=.549,hp=161,lp=7189,room=-15.3)
    hit('bookFlip2',2.823,'Turn toward the counter',-26.7,.038,.004,.377,.682,.31,68,3822,.014,.194,True)
    hit('impactSoft_medium_003',2.948,'The negative opens',-26.4,.001,rate=.643,pan=.21,hp=56,lp=1168)
    hit('impactGlass_medium_004',3.052,'Sun through the counter',-26.9,.001,rate=1046.5/898.,pan=.0,hp=194,lp=6000,room=-13.1)
    hit('clothBelt',3.171,'The first half of the title drops',-27.1,.552,.244,.718,1.27,-.32,68,5111,.109,.066)
    hit('cloth4',3.332,'The other half rises',-27.1,.091,.022,.298,1.014,.29,79,4223,.023,.14,True)
    for i,(t,l,pan) in enumerate(((3.454,-22.3,-.24),(4.281,-23.9,.17),(4.969,-25.1,-.28))):
        # A soft impact supplies the bass. The short metal note supplies the edge.
        hit('impactSoft_heavy_004',t,'Kick '+str(i+1),l,.006,rate=.762 if i<2 else 1.024,
            pan=pan*.34,hp=42,lp=2314,room=-18.7)
        hit('impactPlank_medium_001',t,'Accent on the sliced K '+str(i+1),l-3.63,.024,.004,.38,
            (.774,.93,1.024)[i],pan,133,5838,.005,.163,room=-13.7)
        hit('click_002',t,'First edge of the kick '+str(i+1),l-8.94,.001,rate=(.941,1.071,.812)[i],
           pan=pan,hp=326,lp=11463,room=-21.)
    hit('scratch_002',5.712,'A short scratch across the bottom rule',-30.7,.052,.007,.13,.734,.22,641,7018,.017,.041)
    hit('cloth3',5.997,'The carrier moves up',-25.93,.171,.037,.39,.597,.15,113,8375,.034,.206,True)
    hit('computerNoise_003',6.104,'Tune the last act',-31.3,1.497,1.133,1.937,.674,-.25,513,3197,.331,.461,room=-19.3)
    hit('impactSoft_medium_003',6.339,'HUSH catches',-28.,.004,rate=.671,pan=.14,hp=49,lp=2202)
    hit('cloth1',6.583,'Under the four rules',-31.,.131,.061,.578,.823,-.27,317,7913,.042,.217,room=-23.)
    hit('pluck_002',7.035,'FM settles on the upper C',-28.7,.002,rate=1046.5/1251.,pan=.271,hp=371,lp=6132,room=-18.)
    hit('rollover2',7.248,'The curve returns',-30.6,.023,rate=261.63/270.,pan=-.21,hp=170,lp=4916,room=-12.8)
    hit('clothBelt2',7.636,'The waves go quiet',-34.6,.121,.023,.496,.618,.14,419,3897,.063,.272,room=-21.)
def request(s):
    hit=s.take
    hit('impactSoft_heavy_001',BREAK+.22,'The frequency springs loose',-25.3,.003,rate=.881,pan=.031,hp=51,lp=1479)
    hit('bookFlip2',BREAK+.383,'Up under FM',-24.8,.038,.007,.38,.841,-.29,81,6648,.016,.143,True)
    hit('cloth4',8.557,'The second poster rides up',-27.,.091,.028,.318,.811,.054,167,7613,.013,.21)
    hit('impactPlank_medium_004',8.688,'The first horizontal slot',-25.7,.003,rate=.878,pan=-.38,hp=117,lp=3672)
    hit('bookFlip3',8.835,'Ribbon catches',-28.6,.033,rate=1.27,pan=.114,hp=233,lp=7137)
    hit('impactSoft_medium_003',9.037,'Top row in place',-25.2,.001,rate=.634,pan=-.44,hp=58,lp=1954,room=-17.4)
    hit('glass_005',9.059,'The three times',-32.4,.001,rate=1046.5/2194.,pan=-.59,hp=316,lp=9383)
    hit('bookFlip2',10.162,'Type comes through the stack',-27.8,.038,.011,.327,.547,.21,131,7716,.014,.134,True)
    for k,t in enumerate(INPUT_NOTES):
        hit('rollover2',t/FPS,'Time, name, stage in plain text '+str(k+1),-26.3-.72*k,.023,rate=.974+.236*k,pan=-.59+.59*k,hp=130,lp=7522,room=-19.)
    hit('cloth2',10.827,'Into the prompt',-26.9,.114,.033,.372,.742,-.243,121,7181,.036,.152)
    for k in range(3):
        hit('tick_002',11.099+.083*k,'Paste the concert '+str(k+1),-31.7+.514*k,.001,rate=.652+.101*k,pan=-.48+.134*k,hp=319,lp=9564)
    hit('pluck_001',11.385,'Earliest first',-29.1,.002,rate=523.25/1320.,pan=-.367,hp=167,lp=6944,room=-17.3)
    hit('tick_001',12.598,'Insertion point',-33.,rate=.836,pan=-.148,hp=442,lp=10874)
    hit('cloth3',13.218,'Read the whole question',-29.2,.171,.037,.39,.659,.18,81,4207,.063,.217,True)
    hit('rollover1',13.62,'Pointer enters',-31.1,.003,rate=.761,pan=.593,hp=217,lp=8966)
    hit('cloth4',14.114,'Move toward Send',-29.4,.091,.028,.318,.561,.336,116,4583,.106,.202,True)
    hit('mouseclick1',PRESS,'Send the prompt',-25.32,PRESS_SOUND,rate=1.089,pan=.362,hp=139,lp=6963,room=-17.7)
    hit('mouserelease1',PRESS+.073,'Release Send',-30.56,RELEASE_SOUND,rate=.916,pan=.351,hp=166,lp=5641,room=-22.)
    hit('bong_001',PRESS+.122,'The question lifts',-25.,.002,rate=196./234.,pan=.106,hp=84,lp=3686)
    hit('bookFlip3',PRESS+.292,'The question returns',-28.,.033,rate=.761,pan=-.167,hp=127,lp=5830)
    hit('impactGlass_medium_004',15.243,'The Gemini spark',-31.,.001,rate=783.99/898.,pan=-.566,hp=223,lp=7831,room=-12.3)
    hit('cloth3',15.489,'Words gain space',-27.5,.171,.037,.39,.826,-.031,91,4931,.062,.141,True)
    hit('scratch_004',16.022,'The dark rules take color',-32.4,.02,.0,.279,.571,-.172,171,6481,.008,.201,room=-17.2)
    hit('impactSoft_heavy_001',16.141,'The lineup returns',-25.1,.002,rate=.937,pan=.21,hp=47,lp=1738)
def receipt(s):
    hit=s.take
    hit('bookFlip2',19.66,'Rows reveal the response',-28.1,.038,.011,.327,.721,.107,133,6791,.026,.162,True)
    for k in range(3):
        hit('tick_004',REPLY_NOTES[k]/FPS,'Turn down each column '+str(k+1),-30.5-.54*k,.001,rate=.912-.077*k,pan=-.59+.59*k,hp=161,lp=7522)
    hit('cloth2',20.307,'Each word descends into its field',-27.9,.114,.031,.378,.713,.097,71,6808,.041,.271)
    for k in range(3):
        hit('impactMetal_light_003',20.662+.069*k,'Column rule '+str(k+1),-33.8+.731*k,.007,.0,.241,.494+.07*k,-.41+.41*k,417,8447,.001,.114,room=-22.5)
    hit('pluck_002',20.933,'A sorted response',-27.1,.002,rate=783.99/1251.,pan=-.178,hp=176,lp=7251,room=-15.3)
    hit('rollover2',22.573,'The pointer returns',-31.8,.023,rate=261.63/270.,pan=.314,hp=141,lp=4231)
    hit('cloth4',23.23,'Across the bottom rule',-28.2,.091,.022,.298,.641,-.31,73,4818,.071,.172,True)
    hit('select_006',24.152,'Over Export to Sheets',-30.9,.003,rate=.911,pan=-.123,hp=198,lp=4370)
    hit('mouseclick1',EXPORT,'Click Export to Sheets',-24.92,PRESS_SOUND,rate=.893,pan=-.076,hp=127,lp=6963,room=-18.3)
    hit('mouserelease1',EXPORT+.051,'Release Export to Sheets',-29.46,RELEASE_SOUND,rate=.838,pan=-.076,hp=198,lp=5641)
    hit('impactSoft_heavy_004',EXPORT,'The grid catches the click',-24.6,.006,rate=.763,pan=.01,hp=48,lp=2030)
def sorting(s):
    hit=s.take
    for j,time in enumerate(ORDER_IN+lift for lift in LIFT):
        up=.0 if j==0 else .233
        hit('cloth2' if j==0 else 'cloth3',time+.168,
            'Time lifts '+('18:00' if j==0 else '19:15'),-26.32,.116 if j==0 else .169,.024,.364,
            .737+up,-.62,119,7640,.049,.156,True,room=-16.)
        hit('bong_001',time+.204,'The earlier time crosses',-25.73,.002,rate=(131. if j==0 else 175.)/234.,pan=-.442,hp=51,lp=2240)
        for k,hz in enumerate((392.,523.25,783.99)):
            text=('KICK SUN' if j==0 else 'HUSH FM')+' · '+('time','name','stage')[k]+' crosses'
            hit('pluck_001',ORDER_NOTES[j][k]/FPS,text,-26.16-.93*k,.002,
                rate=hz/1320.*(1. if j==0 else 1.12),pan=(-.581,.0,.511)[k],hp=121,lp=7941,room=-14.7)
        hit('bookFlip3',time+.587,'Stage moves with the act',-28.1,.033,.0,.225,.621+up,.439,134,8831,.011,.104,room=-14.6)
        hit('impactSoft_heavy_001',time+.779,'The crossed strips return to rest',-25.63,.002,rate=.913+up,pan=.24,hp=51,lp=1769,room=-23.)
        hit('tick_002',time+.891,'Last string in register',-30.31,.001,rate=.915+up,pan=.602,hp=317,lp=9321)
def threaded(s):
    hit=s.take
    hit('cloth4',24.706,'The receipt slides up',-29.1,.091,.028,.318,.962,-.176,151,7173,.023,.163,room=-19.)
    hit('tick_001',24.903,'First turn of the progress ring',-32.3,.001,rate=.71,pan=.433,hp=344,lp=8876)
    hit('impactTin_medium_001',25.317,'The new spreadsheet is ready',-30.7,.001,rate=392./523.,pan=.19,hp=144,lp=2198)
    hit('glass_005',25.371,'A little answer above the button',-33.,.001,rate=783.99/2194.,pan=.236,hp=167,lp=8606,room=-15.)
    hit('cloth1',25.799,'Toward Open Sheets',-32.1,.131,.061,.434,.973,.31,217,5116,.054,.179)
    hit('rollover1',26.193,'The highlighted action',-31.4,.003,rate=.911,pan=.199,hp=187,lp=5511)
    hit('mouseclick1',OPEN,'Open Sheets',-24.62,PRESS_SOUND,rate=1.113,pan=.131,hp=149,lp=6963,room=-17.4)
    hit('mouserelease1',OPEN+.067,'Release Open Sheets',-29.76,RELEASE_SOUND,rate=1.001,pan=.118,hp=173,lp=5641)
    hit('bong_001',OPEN+.191,'Sheets takes the foreground',-27.8,.002,rate=174.61/234.,pan=.069,hp=71,lp=2463)
    hit('cloth2',26.88,'The blue letter grows',-25.9,.114,.021,.371,.523,.056,63,5632,.045,.214,True)
    hit('engineCircular_001',27.266,'Around the loop of the e',-30.8,1.983,1.399,2.426,.842,-.118,49,1881,.438,.364,True,room=-16.)
    hit('impactSoft_heavy_001',27.204,'The crossbar opens',-25.2,.002,rate=.743,pan=-.031,hp=43,lp=2646)
    hit('impactWood_light_003',27.364,'Down one printed line',-29.2,.001,rate=392./281.,pan=-.161,hp=172,lp=3282,room=-17.4)
    hit('cloth2',27.531,'Four wires take tension',-31.85,.114,.044,.291,.861,-.382,179,4462,.046,.09,True,room=-17.4)
    for j,hz in enumerate((293.66,349.23,392.,523.25)):
        hit('pluck_002',27.41+.051*j,'Four printed threads '+str(j+1),-33.1-.55*j,.002,
            rate=hz/1251.,pan=-.28+.112*j,hp=223,lp=5211,room=-17.5)
    notes=((27.681,587.33,-.476),(28.061,466.16,-.024),(28.446,523.25,.408))
    for j,(at,hz,pan) in enumerate(notes):
        key=chr(65+j)
        hit('cloth1' if j!=1 else 'cloth3',at-.036,'Weave up column '+key,-28.3-.47*j,.131,.051,.449,.73+j*.092,pan,171,7113,.029,.177,True,room=-17.)
        hit('pluck_001',at,'Printed string for column '+key,-25.1-.79*j,.002,rate=hz/1320.,pan=pan,hp=96,lp=8497,room=-15.3)
        hit('impactWood_light_003',at+.061,'Turn across the middle line on '+key,-30.2+j*.37,.001,rate=hz*.5/281.,pan=pan+.07,hp=211,lp=4147)
        hit('glass_002',at+.211,'The cap on column '+key,-32.8-.31*j,.001,rate=hz*2./1976.,pan=pan+.029,hp=306,lp=7124,room=-13.6)
    hit('cloth4',28.874,'The columns meet',-27.3,.091,.017,.302,.647,.096,119,6712,.031,.199,True)
    for j,(at,hz) in enumerate(((29.11,261.63),(29.303,392.),(29.495,523.25))):
        pan=-.517+.487*j
        hit('impactTin_medium_001',at,'Print the column letter '+chr(65+j),-27.6-.791*j,.001,rate=hz/523.,pan=pan,hp=146,lp=4260)
        hit('tick_002',PRINT_NOTES[j]/FPS,'Print the data under '+chr(65+j),-31.7-.58*j,.001,rate=.812+j*.117,pan=pan,hp=163,lp=9186)
    hit('impactSoft_heavy_004',29.693,'Last intersection',-25.9,.006,rate=.782,pan=.133,hp=40,lp=1746,room=-16.)
    hit('bookFlip2',30.417,'The letterforms narrow',-30.1,.038,.007,.38,.619,-.118,87,7018,.017,.237,True)
    hit('cloth3',30.751,'Letters become cells',-27.6,.171,.037,.39,.61,.063,93,5628,.069,.209)
    for j,t in enumerate((30.838,30.924,31.036)):
        hit('rollover2',t,'Ink reaches the sheet '+chr(65+j),-28.117-.97*j,.023,rate=.931-.139*j,pan=-.518+.491*j,hp=119,lp=7177)
    hit('pluck_002',31.272,'A1 is in focus',-28.1,.002,rate=523.25/1251.,pan=-.371,hp=173,lp=7014,room=-13.7)
def select_row(s):
    hit=s.take
    hit('cloth3',32.206,'Read the new sheet',-30.8,.171,.037,.39,.621,-.281,113,5139,.061,.243,True)
    hit('impactGlass_medium_004',32.518,'The Sheets mark',-33.8,.001,rate=697./898.,pan=-.497,hp=203,lp=5712,room=-16.9)
    hit('rollover1',33.414,'Pointer returns on the sheet',-31.6,.003,rate=.961,pan=.41,hp=211,lp=7291)
    hit('cloth2',33.803,'Find the first act',-31.,.114,.033,.372,.496,-.18,169,4854,.129,.204,True,room=-22.)
    hit('tick_001',CHOOSE-.184,'Over row two',-32.4,.001,rate=.843,pan=-.597,hp=213,lp=7441)
    hit('mouseclick1',CHOOSE,'Select the earliest show',-24.62,PRESS_SOUND,rate=.961,pan=-.561,hp=117,lp=6963,room=-16.7)
    hit('mouserelease1',CHOOSE+.053,'Release row two',-29.66,RELEASE_SOUND,rate=.907,pan=-.526,hp=163,lp=5641)
    hit('impactPlank_medium_004',CHOOSE+.031,'The row comes into focus',-28.1,.003,rate=.847,pan=-.347,hp=48,lp=2251)
    hit('pluck_001',CHOOSE+.158,'KICK SUN at eighteen hundred',-26.4,.002,rate=523.25/1320.,pan=-.127,hp=97,lp=8337,room=-15.1)
def compose(length=LENGTH,alternate=False):
    s=Score(length)
    band(s,alternate)
    tuning(s)
    if length>8.5:request(s)
    if length>ORDER_IN:sorting(s)
    if length>19.38:receipt(s)
    if length>EXPORT+.103:threaded(s)
    if length>ARRIVAL:select_row(s)
    if length>REPRISE:reprise(s)
    if length>TITLE:finish_line(s)
    s.cues=[c for c in s.cues if c["frame"]<round(length*FPS)]
    return s
if __name__=='__main__':
    s=compose(8.52)
    y=s.finish()
    print(len(y),len(s.cues),flush=True)

"""Bring back the three opening timbres as row two opens onto the first show."""
import math
from timing import FLIP

def reprise(s):
    hit=s.take
    hit('cloth3',36.03,'The selected row takes tension',-29.17,.171,.112,.314,.804,-.443,94,5197,.038,.071,True,room=-23.1)
    hit('impactSoft_heavy_004',36.109,'KICK SUN returns on the downbeat',-23.53,.006,rate=.941,pan=-.123,hp=42,lp=2314,room=-18.7)
    hit('impactPlank_medium_001',36.113,'Off the blue edge',-28.76,.024,.004,.217,.831,-.13,133,5838,.005,.136,room=-19.8)
    # The open space here is intentional. The row can breathe before its hour lands.
    hit('bookFlip2',36.264,'The first show opens',-29.60,.038,.018,.158,.914,.199,119,5733,.053,.044,True,room=-24.)
    hit('impactPlank_medium_004',36.546,'The first time and stage',-26.4,.003,rate=.723,pan=.137,hp=53,lp=2521)
    hit('pluck_002',36.569,'Sun catches at the top',-28.59,.002,rate=466.16/1251.,pan=.213,hp=155,lp=6817,room=-17.1)
    hit('computerNoise_003',36.793,'The FM color comes back',-32.72,1.497,1.291,1.735,
        .756,-.295,366,2971,.174,.241,room=-21.3)
    hit('cloth1',36.868,'The rest of the lineup returns',-31.3,.131,.061,.543,.821,-.276,113,6193,.034,.22,room=-19.2)
    for i,(time,hz) in enumerate(((36.947,523.25),(37.073,783.99),(37.213,1046.5))):
        hit('pluck_001',time,'Loop at the foot of the sheet '+str(i+1),-29.1-1.13*i,.002,
            rate=hz/1320.,pan=(-.318,.34,.024)[i],hp=143,lp=6549,room=-15.1)
    hit('impactWood_medium_002',37.083,'All three acts',-30.14,.002,rate=392./307.,pan=-.123,hp=68,lp=2620)
    hit('scratch_004',37.369,'The first rib turns',-34.6,.02,.0,.213,.811,-.57,222,6137,.006,.136)
    hit('cloth2',37.611,'Printed face to reverse',-28.6,.114,.033,.372,.469,-.319,147,7167,.027,.231,True,room=-18.7)
    for i,base in enumerate((.0,.092,.184)):
        for rib in range(4):
            # Each printed strip passes the vertical at its own time.
            mark=FLIP+.255+base+.047*rib+.039*math.sin(math.pi+i*1.89)+.557*.5
            note='Turn '+str(i+1)+' · strip '+str(rib+1)
            pan=(rib-1.5)*.188
            if i==0:
                hz=(349.23,293.66,261.63,233.08)[rib]
                hit('impactWood_light_003',mark,note,-31.17-.84*rib,.001,.0,.147,
                    hz/281.,pan,171,4387,.0002,.087,room=-18.7)
            elif i==1:
                hit('tick_002',mark,note,-36.79-2.37*rib,.001,rate=.821+.071*rib,pan=pan,hp=253,lp=3416,room=-26.8)
            else:
                hz=(392.,523.25,698.46,932.32)[rib]
                hit('pluck_002',mark,note,-33.5-.817*rib,.002,.0,.148,hz/1251.,pan,195,6187,.0002,.199,room=-17.1)
    hit('cloth4',38.166,'Fold leaves the frame',-29.1,.091,.012,.317,.771,.497,184,4811,.034,.183)
    hit('impactSoft_medium_003',38.401,'The last blue band locks',-26.61,.004,rate=.624,pan=.333,hp=69,lp=2314,room=-15.3)
    hit('impactTin_medium_001',38.574,'Three printed acts',-31.7,.001,rate=466.16/523.,pan=.093,hp=197,lp=3349,room=-16.)
def finish_line(s):
    hit=s.take
    hit('cloth3',39.387,'Three impressions lift',-28.6,.171,.047,.39,.621,-.197,81,5391,.047,.228,True)
    hit('cloth4',39.538,'Along the face of the letters',-31.27,.091,.012,.317,.711,.189,159,5539,.034,.183)
    hit('impactWood_medium_002',39.909,'One',-26.1,.002,rate=261.63/307.,pan=-.361,hp=96,lp=2510,room=-16.6)
    hit('cloth2',40.132,'Three edges run into one',-29.1,.114,.037,.359,.717,.273,131,4882,.029,.127)
    hit('impactSoft_heavy_004',40.558,'Sheet',-28.4,.006,rate=.826,pan=.288,hp=45,lp=1893,room=-16.1)
    hit('impactWood_light_003',40.689,'Terminal point',-32.11,.001,.0,.159,1.141,.51,279,5723,.0002,.069,room=-19.)
    hit('pluck_001',40.745,'One sheet in hand',-29.6,.002,rate=392./1320.,pan=.139,hp=71,lp=8376,room=-11.1)
    hit('cloth3',42.146,'Four rules come together',-29.01,.171,.037,.39,.716,-.113,97,5687,.077,.212,True)
    hit('impactWood_light_003',42.322,'The printed seam',-31.3,.001,rate=261.63/281.,pan=-.208,hp=107,lp=2198)
    hit('glass_005',42.583,'Spark',-32.41,.001,rate=1046.5/2194.,pan=-.26,hp=181,lp=7102,room=-13.1)
    hit('glass_005',42.716,'A short answer in the spark',-38.1,.001,rate=1567.98/2194.,pan=-.16,hp=223,lp=7269,room=-10.7)


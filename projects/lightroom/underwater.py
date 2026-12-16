"""Foley and gain moves for the other frame in the filmstrip."""
from through import track
from score import *
from strip import NEW_ON,NEW_OFF,LAND_ON,LAND_OFF,WATER_ON,WATER_OFF,CREATE_ON,CREATE_OFF
DURATION=44.
def select_lake(m):
    cue=m.sound
    cue('scratch_002',24.926,'Run to the filmstrip',-13.31,speed=.413,pan=-.16,reverse=True,band=(415,8420))
    cue('switch_007',25.237,'Second frame on the rail',-11.82,speed=.716,pan=.19)
    cue('tick_002',25.516,'Hover over the lake',-14.72,speed=.785,pan=.292)
    for a,b,name,pitch,pan in [
        (NEW_ON,NEW_OFF,'Second photograph',.91,.307),
        (LAND_ON,LAND_OFF,'Select Landscape',1.112,.084),
        (WATER_ON,WATER_OFF,'Water checkbox',1.221,-.241),
        (CREATE_ON,CREATE_OFF,'Create the water mask',.97,.16)]:
        cue('click_003',a,name+' press',-8.98,speed=pitch*.84,pan=pan,fade=(.0,.003))
        cue('toggle_004',b,name+' release',-14.46,speed=pitch*.59,pan=pan,band=(136,1790))
        m.hold(a-.032,b-a+.068,-3.3,.102)
    cue('photo.ogg',NEW_OFF+.102,'Engage the longer exposure',-11.29,trim=.107,length=.331,speed=.861,pan=-.167,band=(117,6210))
    cue('scratch_005',26.192,'Rack the lens to the lake',-17.26,speed=.479,pan=.17)
    cue('switch_002',26.562,'Raise the new palette',-14.71,speed=.763,pan=.381)
    cue('switch_007',27.013,'Reveal landscape choices',-13.31,speed=1.061,pan=.052)
    cue('tick_002',27.283,'Hover over Water',-16.2,speed=.818,pan=-.264)
    cue('drop_004',27.688,'Set the lake overlay',-12.31,speed=.634,pan=-.186,band=(125,5600))
    cue('switch_003',28.402,'Water mask seated',-12.285,speed=.816,pan=.173,band=(185,7900))
    cue('glass_002',28.514,'Water mask pin',-15.67,speed=.798,pan=-.313)
    cue('park_ambience_river.wav',28.554,'First water behind the mask',-19.31,trim=44.62,length=3.056,speed=1.147,fade=(.77,.68),band=(152,4600),pin=.947,pan=-.15)
    cue('scratch_005',29.537,'Slip through the water overlay',-15.59,speed=.568,pan=.084,reverse=True)
    cue('bong_001',29.835,'Cross the picture plane',-12.62,speed=.334,band=(62,1200))
    m.hold(29.72,.563,-4.95,.15)
def water_score(m):
    cue=m.sound
    cue('park_ambience_river.wav',30.208,'The water opens out in stereo',-13.89,trim=127.091,length=2.978,speed=.893,fade=(.723,.947),band=(105,10900),pin=.62,pan=.063)
    cue('splash1_0.wav',30.287,'Incoming ripple',-8.872,trim=.496,length=.918,speed=.526,pan=.21,band=(119,7500))
    cue('splash2_0.wav',30.604,'Raise the one',-11.496,trim=.628,length=.804,speed=.943,pan=-.218)
    cue('glass_003',30.855,'Catch the zero',-14.872,speed=.704,pan=.162,band=(355,6150))
    cue('splash1_0.wav',31.02,'The word seconds rises',-12.616,trim=.52,length=.629,speed=1.276,pan=.237,reverse=True,band=(134,9410))
    cue('glass_006',31.306,'The final s',-15.822,speed=.871,pan=.338)
    cue('drop_004',31.438,'Period under the ten',-15.857,speed=.778,pan=.352,band=(301,5200))
    m.hold(30.446,.913,-2.841,.19)
    cue('park_ambience_wind.wav',32.739,'Lift the surface off the numerals',-16.227,trim=76.983,length=2.954,speed=1.256,pan=-.11,pin=.83,reverse=True,fade=(.814,1.142),band=(152,8410))
    cue('splash1_0.wav',32.927,'Break up the one',-12.134,trim=.497,length=.931,speed=.751,reverse=True,pan=-.276)
    cue('splash2_0.wav',33.079,'Break up the zero',-13.976,trim=.593,length=.713,speed=.953,reverse=True,pan=.329)
    cue('glass_006',33.382,'The letters catch the light',-17.243,speed=.512,pan=.163)
    cue('park_ambience_river.wav',33.813,'Arc across the water',-16.07,trim=98.996,length=3.91,speed=1.428,pan=.081,pin=1.091,fade=(.881,.741),band=(124,11500))
    cue('switch_006',34.068,'The reflected summit',-14.79,speed=.453,pan=.143,band=(158,4900))
    cue('park_ambience_wind.wav',34.798,'The sky takes the reflection',-15.42,trim=62.44,length=3.618,speed=1.556,pan=-.123,reverse=True,fade=(.71,.66),band=(198,12350),pin=1.007)
    for j in range(3):
        cue('glass_003',34.765+j*.135,'Reflected light '+str(j+1),-18.27+j*.72,speed=.633+j*.148,pan=.62-.571*j,reverse=True,band=(192,8760))
    cue('bong_001',35.095,'Join the photographed ridge',-13.761,speed=.426,band=(76,2500))
    m.hold(32.913,.46,-2.468,.347)
    m.hold(34.575,.494,-1.691,.124)
    cue('scratch_002',35.809,'Print Same peak in the sky',-16.422,speed=.579,pan=-.285,reverse=True,band=(376,7350))
    cue('glass_003',36.146,'Hold the upper line',-16.049,speed=.676,pan=-.162,band=(578,6380))
    cue('splash2_0.wav',36.412,'Print New light on the lake',-13.752,trim=.606,length=.916,speed=.563,pan=.108,reverse=True,band=(139,7680))
    cue('glass_006',36.786,'Hold the lower line',-17.27,speed=.817,pan=.293,band=(277,6840))
    m.hold(36.163,.594,-1.659,.219)
    cue('park_ambience_wind.wav',38.236,'The fine type dissolves into cloud',-17.893,trim=98.26,length=2.955,speed=.976,pan=-.161,pin=.542,fade=(.525,.391),band=(131,7910))
    cue('park_ambience_river.wav',38.594,'The heavier type descends into the reflection',-15.709,trim=126.841,length=3.28,speed=1.271,pin=.824,fade=(.821,.352),band=(127,7850))
    cue('splash1_0.wav',38.633,'Last letter leaves the water',-15.628,trim=.52,length=.806,speed=.644,pan=.268,band=(118,6800))
def close(m):
    cue=m.sound
    cue('switch_007',40.067,'Wind the shutter',-10.716,speed=.662,pan=-.072)
    for j,k in enumerate(['click_005','tick_001','click_002','tick_004','click_003']):
        cue(k,40.122+j*.041,'Stack leaf '+str(5-j),-15.382+j*.681,speed=.782-j*.082,pan=-.273+j*.137,band=(128,6330))
    cue('photo.ogg',40.337,'Close on the horizon',-7.368,speed=.847,band=(82,10520))
    cue('click_003',40.345,'Second curtain reaches its stop',-10.052,speed=.329,pan=-.067,band=(312,4320))
    cue('bong_001',40.358,'The two rails seat',-11.715,speed=.391,band=(68,2620))
    cue('glass_006',40.75,'Light enters the application mark',-18.986,speed=.679,band=(299,4980))
    cue('switch_006',41.022,'App mark settles',-17.22,speed=.41,band=(93,2070))
    m.hold(39.911,.23,-2.769,.177)
    m.hold(40.214,.239,-6.686,.069)
    m.hold(40.471,.35,-2.412,.113)
def make(duration=DURATION):
    m=track(duration)
    select_lake(m);water_score(m);close(m)
    return m
def record(tag):
    m=make()
    print('sfx',meter(m.sfx),'mus',meter(m.song),'contacts',len(m.notes),flush=True)
    m.write(tag)
if __name__=='__main__':record('dusk-a')

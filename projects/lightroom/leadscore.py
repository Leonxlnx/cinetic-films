"""Foley for the camera, the mask and the exposure control."""
from score import *
from bench import TOOL_IN,TOOL_OUT,SKY_IN,SKY_OUT,NEEDLE,RELEASE,DETECT,stop_at
def camera(m,weighted=True,chunk=True):
    cue=m.sound
    cue('park_ambience_wind.wav',.024,'Air inside the open curtain',-18.9,trim=15.5,length=2.03,speed=1.19,pan=-.08,band=(130,13100),fade=(.16,.41),pin=.06)
    cue('switch_007',.1167,'Shutter lever',-9.25,speed=.644,pan=.28)
    cue('scratch_002',.368,'Brush against the rail',-15.67,speed=.33,pan=-.14,reverse=True,band=(630,10500))
    for j,k in enumerate(['click_003','tick_004','click_002','tick_001','click_005']):
        cue(k,.469+j*.058,'Close leaf '+str(j+1),-13.77+j*.26,speed=.476+j*.071,pan=.63-j*.28)
    cue('photo.ogg',.812,'The fraction comes to rest',-8.,speed=.84,band=(93,10300))
    cue('bong_001',.836,'Focal plane seats',-14.15,speed=.41)
    cue('glass_006',1.123,'Light along the fraction',-19.72,speed=.71,pan=-.07)
    m.hold(.0,.356,-3.1,.101)
    m.hold(.701,.276,-5.7,.108)
    cue('park_ambience_wind.wav',2.45,'Release the shutter',-16.58,trim=38.7,length=4.74,speed=1.72,reverse=True,fade=(.476,.57),pin=.591)
    cue('switch_006',2.426,'Opening leaf',-10.9,speed=.83,pan=-.16)
    cue('scratch_005',2.502,'Pass the film gate',-14.67,speed=.56,pan=.13)
    cue('bong_001',2.589,'Rebound in the housing',-13.81,speed=.376)
    if weighted:
        cue('photo.ogg',2.477,'Drag on the second curtain',-13.6,trim=.107,length=.182,speed=.438,band=(102,2770),fade=(.029,.11))
        cue('switch_007',2.469,'Release the second curtain',-12.31,speed=.571,pan=.086,band=(0,870))
        if chunk:
            cue('click_003',2.441667,'Metallic stop on the moving shutter',-9.36,speed=.329,pan=-.085,band=(312,4320),fade=(.0,.004))
            cue('switch_002',2.454167,'Body resonance',-13.11,length=.057,speed=.411,pan=.093,band=(281,1990),fade=(.0,.046))
        m.hold(2.297,.338,-4.76,.126)
    else:m.hold(2.309,.281,-3.9,.127)
    cue('park_ambience_wind.wav',3.31,'Spindrift',-20.14,trim=7.55,length=4.3,speed=.8,pan=.085,band=(258,9300),fade=(.826,.93),pin=1.34)
    for j,k in enumerate(['What','would','you']):
        cue('glass_003',3.179+j*.082,'Unfold “'+k+'”',-18.7-j*.42,speed=.931-j*.092,pan=-.62+j*.265)
    for j,k in enumerate('change?'):
        cue(['tick_002','tick_001','tick_004'][j%3],3.386+j*.041,'Turn the '+k,-16.94+j*.26,speed=.451+j*.076,pan=-.69+.211*j)
    cue('drop_004',3.741,'Question dot locks',-13.65,speed=.644,pan=.27)
    cue('switch_003',3.921,'Paper recoil',-16.96,speed=1.15,band=(42,5220))
    m.hold(3.12,.716,-1.62,.175)
def masking(m,darker=True):
    cue=m.sound
    cue('scratch_005',5.816,'Enter the punctuation',-15.81,speed=.686,pan=.08,reverse=True,band=(122,8350))
    cue('bong_001',5.986,'A solid dot of ink',-11.71,speed=.392)
    for j in range(4):
        cue('glass_006',6.007+j*.035,'Open mask row '+str(j+1),-17.18-.61*j,speed=.757+.113*j,pan=-.25+.156*j)
    cue('switch_002',6.229,'Mask tool comes into view',-12.14,speed=.931,pan=.26)
    m.hold(5.842,.442,-2.62,.134)
    def mouse(down,up,verb,pitch,pan):
        cue('click_003',down,verb+' press',-8.98,speed=pitch*.84,pan=pan,fade=(.0,.003))
        if darker:
            cue('toggle_004',up,verb+' release',-14.84,speed=pitch*.585,pan=pan,band=(136,1790))
        else:
            cue('toggle_004',up,verb+' release',-10.72,speed=pitch*.84,pan=pan)
        m.hold(down-.038,up-down+.076,-3.21,.119)
    mouse(TOOL_IN,TOOL_OUT,'Masking tool',1.013,.29)
    cue('scratch_004',6.919,'Open the panel',-16.91,speed=.392,pan=.13)
    cue('tick_002',7.501,'Hover over Sky',-14.74,speed=.759)
    mouse(SKY_IN,SKY_OUT,'Select Sky',1.154,.063)
    cue('switch_007',8.174,'Add a sky mask',-12.9,speed=1.151,pan=.143)
    cue('park_ambience_wind.wav',DETECT,'Sky boundary',-17.4,trim=32.4,length=2.17,speed=1.285,reverse=True,pan=-.14,fade=(.43,.68),pin=.39,band=(508,12400))
    cue('glass_002',DETECT+.187,'Place the pin',-15.82,speed=.847,pan=-.37)
    m.hold(8.272,.615,-1.68,.176)
    cue('scratch_002',10.174,'Move to Light',-16.61,speed=.368,pan=.28)
    cue('switch_002',10.937,'Exposure track comes forward',-14.47,speed=.735)
    cue('click_005',NEEDLE,'Exposure press',-8.73,speed=.731,fade=(.0,.003))
    cue('switch_003',NEEDLE+.052,'Clear the overlay',-16.64,speed=.83,band=(126,10200))
    cue('scroll_001',11.819,'Exposure carriage',-19.73,speed=.74,pan=.119,band=(260,5200))
    for j in range(1,11):
        first=next(k for k in range(685,786) if stop_at(k/60.)>=j*10)
        cue('tick_004',first/60.,f'Exposure passes -{j/10:.1f}',-15.7-.81*abs(j-5),speed=.931-.031*j,pan=.18-.033*j)
    cue('toggle_001',RELEASE,'Exposure release',-10.7,speed=.764,pan=.023)
    m.hold(11.522,1.43,-2.26,.136)
def test(length=8.2666666667):
    m=Mix(length);m.music(186.)
    camera(m);masking(m)
    print('sfx',meter(m.sfx),'mus',meter(m.song))
    m.write('prelude')
if __name__=='__main__':test()

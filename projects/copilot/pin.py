"""Print and keyboard accents. Each audio cue names the instant of impact."""
from score import *
from register import PRESS

def stamp(m,frame=PRESS,offset=0.,pan=.27,pitch=1.):
    def hit(src,delta,action,gain,speed,**opts):
        m.sound(src,(frame+delta)/60.+offset,action,gain,speed=speed*pitch,pan=pan,**opts)
    hit('scroll_003',-33.,'Key enters the gutter light',-16.5,.51,reverse=True,band=(95,7400))
    hit('click_002',-26.,'Stem comes to rest',-15.,.66)
    hit('switch_007',-1.6,'Plastic stem',-13.6,.8,length=.083,band=(230,4300))
    hit('keypress-007.wav',0.,'Keycap contact',-7.9,.88,band=(96,6500))
    hit('click_005',0.,'Tab contact',-8.,.68)
    hit('bong_001',.12,'Bed under the key',-11.2,.43,band=(82,970))
    hit('click_001',5.3,'Scissor return',-13.2,.71,band=(130,4600))
    hit('click_004',8.1,'Stem catches',-12.7,.95)

def ruffle(m,frame=PRESS,offset=0.):
    def hit(src,delta,action,gain,speed,**opts):
        m.sound(src,(frame+delta)/60.+offset,action,gain,speed=speed,**opts)
    hit('click_004',29.,'Release the numerical stamp',-11.2,.61,pan=-.12,band=(84,6200))
    hit('switch_007',35.5,'Flex the stem',-15.,.41,length=.103,pan=-.12,band=(108,1870),fade=(.017,.06))
    hit('book_flip.5.ogg',50.,'The first rib starts to bend',-13.7,.74,trim=.151,length=.39,pan=-.26,band=(142,4730),fade=(.08,.08))
    for k in range(12):
        t=k/11.
        hit(('tick_001','click_003','click_002')[k%3],50.+k*1.69,'Carbon leaf '+str(k+1),-14.3-.26*k,.63+.31*t,
            pan=-.52+1.04*t,band=(170,6200))
    hit('bong_001',59.,'Rise over the cut',-10.7,.52)
    hit('scratch_004',68.,'Release the fan',-15.5,.48,reverse=True,pan=.28,band=(124,2400))
    for k in range(6):
        hit(('switch_004','switch_005','switch_006')[k%3],87.+2.87*k,'Iris pair '+str(k+1),-12.8-.5*k,.58+.061*k,
            pan=-.69+.25*k,band=(90,6900))
    hit('scroll_003',129.,'Draw the central seam together',-14.3,.42,reverse=True)
    hit('click_002',151.8,'Register',-8.,.56,pan=-.07)
    hit('toggle_004',155.,'Confirm flush',-11.,.65,pan=.09)
    hit('bong_001',155.3,'Contact bloom',-10.8,.46)
    hit('book_flip.4.ogg',195.,'Skim the spine',-18.1,.56,pan=.41,band=(141,3700),fade=(.14,.24))
    hit('maximize_007',293.,'Unfold the print',-14.1,.64,reverse=True,band=(120,5600))
    hit('snd_close_map.wav',340.,'Lift the folded print by both ends',-15.77,.75,reverse=True,
        trim=.182,length=1.255,pan=-.04,band=(198,3840),fade=(.28,.33))
    for k in range(12):
        t=k/11.
        delta=302.+46.*(t**1.16)
        hit(('click_001','click_004','click_003','tick_002')[k%4],delta,'Pleat sweeps up '+str(k+1),-16.+3.*sin(pi*t),.54+.33*t,pan=-.62+1.24*t,
            band=(150,4800))
    hit('switch_007',349.5,'Reverse flex',-15.,.44,band=(80,1700),length=.134,fade=(.009,.076))
    hit('switch_004',391.,'Saddle flattens',-11.6,.81,pan=-.31)
    hit('click_002',396.2,'Back in register',-14.3,.72,pan=.34)

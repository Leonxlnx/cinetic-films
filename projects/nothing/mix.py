"""The contact sheet and sound design. Edited takes retain their physical attack."""
from soundstage import *

def wheel_stops():
    rows=[];phase=0
    for start,end,travel in [(650.,683.,3),(700.,743.,4),(752.,776.,4),(787.,808.,-2),(811.,822.,1)]:
        for i in range(abs(travel)):
            q=(i+.5)/abs(travel)
            alpha=q**(1./1.94)
            u=alpha/(alpha+(1.-q)**(1./1.94))
            phase+=1 if travel>0 else -1
            rows.append((round(start+(end-start)*u),phase))
    return rows

def score(begin=0,end=2700,release='latch'):
    p=Palette(begin,end)
    # The sampler entering over the crown shares air with the wing. One real
    # camera stop follows the glint into the optically matched aperture.
    p.cut(19,655322,.264,.428,-22.3,-.24,speed=.817,lead=.21,hp=185.,lp=9200.,fadein=.081,fadeout=.173)
    p.passby(39,-24.3,.04,.62,.126,1.)
    p.cut(57,696760,.40,.219,-11.25,-.03,'The bird’s pupil cuts to the aperture.',speed=1.053,lead=.036,hp=172.)
    p.hand(57,-19.,body=176.)
    p.glass(61,78,-25.,.09,.216,delay=1.1)
    p.cut(91,553077,.186,.174,-14.3,-.028,'The lens barrel reaches the blue shell.',speed=.924,lead=.079,hp=138.)
    p.passby(94,-22.2,-.12,.42,-.238,-1.)
    p.cut(141,696755,8.702,.283,-24.8,-.25,speed=1.42,lead=.092,hp=495.,lp=12091.)
    p.cut(160,553077,1.742,.074,-18.7,-.21,lead=.013,hp=168.,fadeout=.016)
    p.hand(166,-16.2,-.16,211.)
    p.cut(166,271010,.758,.637,-9.1,-.094,'The orange shutter reaches its lower stop.',speed=1.43,lead=.027,hp=157.,lp=13150.)
    p.passby(170,-25.1,.051,.23,.417,-1.)
    p.cut(225,655322,5.872,.557,-17.32,.02,'The near wingtip crosses the body line.',speed=.752,lead=.249,hp=191.,lp=10430.,fadein=.107,fadeout=.21)
    p.passby(237,-24.,-.15,.72,-.46,-1.)
    p.cut(312,655322,3.412,.284,-25.1,-.18,speed=.82,lead=.16,hp=226.,lp=8211.,fadein=.034,fadeout=.087)
    p.passby(338,-19.2,.09,.496,-.216,1.,'The leading blue feathers cross the close view.')
    p.cut(354,655322,8.532,.419,-23.9,-.08,speed=.87,lead=.196,hp=203.,lp=7912.,fadein=.074,fadeout=.17)
    # Twelve glimpses then a drop into the ligatures. The score breathes
    # behind the held line so the individual dry wheel contacts can read.
    p.glass(393,73,-25.,-.31,.161,character=1)
    p.roller(412,-19.94,-.17,.71,'Clear slits separate the wing stroke into moments.')
    p.passby(451,-22.5,.06,.47,-.042,-1.)
    p.cut(480,696755,14.49,.309,-15.8,.07,'The image strips compress to the letter widths.',speed=1.278,lead=.146,hp=319.,lp=12100.)
    p.glass(500,78,-26.,-.11,.188,delay=-.5)
    p.glass(526,81,-18.96,.13,.207,'The last letter and stop take their ink.')
    p.cut(595,352875,3.544,.134,-22.1,.09,speed=1.36,lead=.017,hp=265.)
    p.passby(595,-20.4,-.03,.554,.14,-1.,'The orange stop sweeps beneath the closing letters.')
    p.cut(623,696760,.902,.149,-14.74,.043,'The twelve notches land on the review display.',speed=1.03,lead=.019,hp=177.)
    p.hand(623,-18.3,.11,138.)
    stops=[.064,.530,1.012,3.064,3.544,4.102,4.564,5.112,.53,1.536,2.06,4.102,1.012,3.064]
    for j,(f,k) in enumerate(wheel_stops()):
        action={0:'The dial passes the first detent.',4:'The dial selects the sixth view.',10:'The last of the twelve views engages.',12:'The review wheel steps back to the tenth view.'}.get(j,'')
        pan=.158 if 700<=f<749 else .277
        p.cut(f,352875,stops[j],.084,-11.93 if action else -15.24+(j%3)*.51,pan,action,
              speed=1.01+.034*(j%4),lead=.014,hp=118.,lp=11300.,fadein=.0017,fadeout=.016,delay=(j%3)*.39)
        if 700<=f<749:
            p.hand(f,-17.2+.47*(j%3),pan,body=231.+10.7*(j%3),delay=.36)
    p.passby(707,-27.,.16,.238,.066,1.)
    p.cut(823,696755,6.162,.317,-24.7,.26,speed=1.33,lead=.073,hp=326.,lp=7520.)
    # Press, emboss, spread and laminate.
    p.cut(898,553077,1.012,.23,-10.65,.079,'The silver Print switch bottoms out.',speed=.905,lead=.11,hp=103.,lp=14990.)
    p.hand(900,-14.3,.073,164.)
    p.cut(931,696755,15.358,.476,-18.7,-.11,'The first word is impressed in the paper.',speed=1.261,lead=.137,hp=204.,lp=11050.)
    p.glass(950,73,-25.,.12,.216)
    p.passby(1009,-16.9,-.04,.637,-.083,1.,'The blue ink edge passes through the lettering.')
    p.cut(1019,696755,14.49,.278,-23.1,-.04,speed=.63,lead=.118,hp=137.,reverse=True,fadein=.073)
    p.cut(1087,413838,.13,.746,-20.3,-.113,'The press lays the first colored bands.',speed=1.08,lead=.041,hp=179.,lp=6280.,fadeout=.092)
    p.glass(1095,76,-26.,-.14,.218,character=1)
    p.roller(1128,-22.36,.16,.813,'The bands subdivide into interlaced exposures.')
    p.cut(1195,696763,14.794,.41,-25.6,.07,speed=.81,lead=.138,hp=198.,lp=12560.,fadein=.024,fadeout=.121)
    p.glass(1201,72,-24.1,-.31,.327,character=1)
    p.glass(1216,76,-22.9,-.17,.316,character=1)
    p.glass(1232,79,-17.3,.16,.384,'The cylindrical surface covers the interlaced ink.',character=1)
    p.passby(1237,-21.,-.117,.745,-.36,1.)
    p.cut(1257,696760,2.82,.262,-16.9,.26,speed=1.43,lead=.055,hp=248.,lp=13630.)
    p.passby(1344,-19.8,-.032,.684,.16,-1.)
    p.cut(1350,696760,3.232,.189,-14.4,-.01,'The refracted fragments resolve into the kingfisher.',speed=1.12,lead=.026,hp=167.)
    p.glass(1350,78,-22.66,.08,.28)
    p.cut(1427,696755,8.702,.341,-17.9,-.07,'Light catches the leading edge of the print.',speed=1.094,lead=.084,hp=324.,lp=11240.)
    # Speed follows a recorded instant transport, aligning both its electric
    # start and mechanical release to the visible motion of the card.
    feed_rate=(15.822-12.086)*60./(1726.-1519.)
    p.cut(1519,696763,12.086,3.608,-12.4,.039,'The output rollers take up the print.',speed=feed_rate,lead=.143,hp=171.,lp=11960.,fadein=.038,fadeout=.033)
    p.cut(1519,696763,9.242,.224,-14.5,.077,speed=1.24,lead=.041,hp=104.,lp=5680.,fadeout=.07)
    p.cut(1529,696763,9.55,2.1,-17.7,.057,speed=.948,lead=.074,hp=214.,lp=4250.,fadein=.09,fadeout=.21)
    p.hand(1519,-17.2,.07,170.)
    p.passby(1575,-23.1,.08,.277,-.14,1.)
    p.cut(1660,696755,5.504,.437,-24.9,-.019,speed=1.11,lead=.06,hp=419.,lp=11100.)
    p.cut(1726,696763,15.822,.441,-10.65,-.021,'The feed stops at the lower margin.',speed=feed_rate,lead=.147,hp=150.,lp=11990.,fadein=.018,fadeout=.071)
    p.cut(1787,696755,14.49,.442,-14.55,.14,'The print slips free of the slot.',speed=.946,lead=.087,hp=223.,lp=13990.)
    p.passby(1800,-21.6,-.123,.429,.073,-1.)
    # Changing viewing angle. No repetitive soundtrack on the twelve optical
    # steps. The only sustained sound here belongs to the act of turning stock.
    p.cut(1838,696755,15.50,.351,-16.46,-.16,'The first tilt passes through the center view.',speed=.846,lead=.197,hp=388.,lp=11940.,fadein=.086,fadeout=.105)
    p.cut(1916,696755,16.104,.555,-18.4,.19,'The return tilt plays the downstroke.',speed=.904,lead=.213,hp=384.,lp=11700.,fadein=.037,fadeout=.12)
    p.passby(1993,-24.6,-.072,.384,-.04,1.)
    p.cut(2050,696755,17.956,.452,-13.75,-.07,'The print crosses edge-on for the first time.',speed=1.076,lead=.226,hp=288.,lp=12700.,fadein=.041,fadeout=.069)
    p.passby(2050,-19.46,-.04,.526,-.124,-1.)
    p.glass(2079,80,-25.4,.03,.245)
    p.cut(2222,696755,14.49,.587,-17.3,.041,'The reverse gives way to the camera and print.',speed=1.18,lead=.179,hp=297.,lp=11300.,fadein=.035,fadeout=.126)
    p.passby(2227,-21.1,.23,.497,-.08,1.)
    p.cut(2267,696760,13.026,.166,-18.43,.231,speed=.731,lead=.043,hp=91.,lp=8484.)
    p.hand(2267,-18.71,.14,126.)
    p.cut(2348,655322,3.412,.483,-22.8,-.16,speed=.914,lead=.275,hp=168.,lp=8060.,reverse=True,fadein=.073)
    p.passby(2363,-18.75,-.12,.488,-.119,1.,'The printed bird returns to open air.')
    p.cut(2385,655322,5.872,.23,-22.6,-.062,speed=.924,lead=.172,hp=189.,lp=8400.,fadein=.039,fadeout=.056)
    p.cut(2409,655322,1.826,.336,-24.1,.024,speed=.785,lead=.197,hp=133.,lp=8290.,fadein=.048,fadeout=.099)
    p.roller(2416,-23.6,.07,.497)
    p.cut(2428,696755,5.504,.239,-20.45,-.04,'The diagonal cut reaches the live wing.',speed=1.25,lead=.126,hp=279.,lp=14100.)
    p.glass(2446,73,-25.8,-.129,.187,character=1)
    p.glass(2456,78,-24.5,.013,.201,character=1)
    p.glass(2466,81,-23.1,.108,.223,'The last vane takes the cobalt ink.',character=1)
    p.passby(2503,-24.1,-.09,.513,-.211,-1.)
    p.cut(2532,553077,1.824,.158,-18.9,-.091,'The wing settles to the left of the name.',speed=1.26,lead=.043,hp=214.,lp=11020.)
    if release=='glass':
        p.glass(2588,73,-23.4,-.047,.753,'The centered Kiprill mark locks.')
        p.glass(2588,85,-32.3,.097,.512,delay=11.8)
        p.glass(2588,61,-26.1,.022,.621,delay=1.9)
    else:
        p.latch(2588,-19.82,-.041,'The centered Kiprill mark locks.')
        p.hand(2588,-22.3,.041,149.,delay=1.48)
    return p

def audition():
    # Separate short audio sections for the design desk. No picture renderer.
    for a,b,name in [(80,406,'release'),(596,1038,'controls'),(1101,1395,'register'),(1475,1819,'transport'),(2288,2700,'sig')]:
        p=score(a,b)
        x,m=produce(a,b,p)
        wave_audition(x,'audio-'+name+'.wav')
        guard.budget(D,10)
    print('Wheel contacts',wheel_stops(),flush=True)

def master_audio():
    p=score()
    x,stats=produce(0,2700,p,master=True)
    file=M/'mix-48.wav'
    sf.write(file,x,SR,subtype='PCM_24')
    (D/'cues.json').write_text(json.dumps([q.row() for q in p.contacts()],indent=2,ensure_ascii=False),encoding='utf8')
    data=dict(music='paper',cuts=OPTIONS['paper'],levels=stats,contacts=[q.entry() for q in p.items])
    (P/'mix-log.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
    return file

if __name__=='__main__':
    if 'master' in sys.argv:master_audio()
    elif 'verify' in sys.argv:evidence(D/'final.mp4',score())
    else:audition()

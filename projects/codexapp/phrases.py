"""Foley articulation tests and final source-level voices."""
from sonics import *
def switch(ms=97,p=.0,speed=1.,time=.0,body=.226,hold=.0,soft=.0):
    """Match the physical down and release, or keep either half on its own."""
    lead=Layers()
    a=mic('mouse',ms,speed,.082,lo=311.,hi=14700.,overdrive=1.46)
    b=mic('mouse',242,speed*1.051,.071,lo=332.,hi=15400.,overdrive=1.18)
    actual=selected('mouse',ms)['ms']==97
    lead.add(a,0.,.0,p)
    if actual and time:
        lead.add(b,-2.14+soft,time,p+.029)
    if body:
        tap=palm(12932 if actual else 10760,.956*speed,.054)
        lead.add(tap,body,.0017,p*.66,'gain')
        if actual and time:lead.add(tap,-21.5,time+.0007,p*.7)
    return scatter(lead.print(clip=1.14),0,-20.)
def command(key=6214,p=.0):
    lead=Layers()
    lead.add(keycap(key,.904,.093),.0,.0,p)
    lead.add(keycap(6937,.811,.054),-10.,.051,p+.04)
    lead.add(soft_hit(51.,.083,.69),-13.,.003,p*.6)
    return scatter(lead.print(clip=.793),0,-17.)
def phrase(n=0):
    keys=(6214,6937,1549,12654,1086,991,17056,1408,22894,19555,21530,2275,991)
    if n==0:
        data=[
            (431,6214,1.08,-1.7,-.32),(433,2275,.977,-5.7,-.29),
            (436,6937,.90,-2.1,-.28),(439,1086,1.15,-7.0,-.20),
            (441,12654,1.087,-.91,-.17),(444,1408,.973,-4.7,-.079),
            (446,1549,1.18,-5.1,-.055),(448,22894,.811,-2.16,-.023),
            (453,19555,1.19,-3.0,.021),(455,21530,1.046,-1.86,.074),
            (459,17056,.887,-3.7,.11),(462,2275,.929,-3.64,.177),
            (465,6214,1.12,-4.2,.19),(467,1086,1.191,-.8,.22)]
    elif n==1:
        data=[(549,6937,1.14,-1.,-.28),(552,17056,.96,-3.1,-.25),
              (554,6214,1.21,-.3,-.17),(558,12654,1.04,-4.2,-.12),
              (560,1086,.97,-4.9,-.08),(562,1408,.87,-2.,-.05),(564,19555,.86,-4.,.0)]
    else:
        data=[(1457,1086,.87,-1.,-.19),(1459,19555,.71,-6.8,-.143),
              (1463,1408,1.03,-.74,-.08),(1465,6214,.92,-4.8,-.05),
              (1468,17056,.989,-2.3,-.042),(1471,2275,.99,-6.8,.04),
              (1473,12654,.911,-3.1,.08),(1477,6937,1.1,-.8,.115),
              (1479,22894,1.084,-3.4,.15)]
    base=data[0][0]
    group=Layers()
    for i,(frame,ms,speed,level,pan)in enumerate(data):
        tap=keycap(ms,speed,.055 if i%3 else .077,.76)
        t=(frame-base)/60.+(.00037 if i%2 else .0)
        group.add(tap,level,t,pan)
    return scatter(group.print(clip=1.06),0,-18.)
def wet(material=0,p=.0):
    group=Layers()
    root=(72.,68.,75.,77.)[material]
    group.add(plip(root,.561),-1.6,.0,p)
    group.add(palm(12932,.84,.061),-7.5,.0006,p*.7)
    group.add(mic('paper',8344,1.56,.022,lo=1782.,hi=14660.),-12.,-.001,p+.072)
    group.add(chimes(root+12.,1246,.173,.434,.108),-14.,.021,p-.047)
    return scatter(group.print(clip=.726),1,-16.)
def hover(v=0,p=.15,k=1.):
    launch=Layers()
    air0=velvet('silk',3570,.317,.804,.588,.54,True,116.,7290.)
    air1=velvet('silk',5934,.455,.379,.358,-.688,False,190.,5920.,1.62)
    skin=velvet('paper',2697,.121,.634,.396,.061,False,334.,8960.)
    if v==0:
        launch.add(air0,-14.5,.017,(p+.21,p-.166))
        launch.add(air1,-13.7,.172,(p,.36,-.16))
        launch.add(wet(0,p),-.58,.0)
        launch.add(chimes(80.,1476,.406,.43,.031),-13.4,.068,-.17)
        launch.add(chimes(84.,769,.586,.32,-.04),-17.5,.137,.24)
    if v==1:
        launch.add(air1,-12.1,.148,(-.57,p,.22))
        launch.add(skin,-8.4,.018,(p+.17,p-.07))
        launch.add(mic('palm',4028,1.16,.038),-5.8,.0,p)
        launch.add(note_cloud(77.,.216,-.44,.044,.00138,32,.61,.006),-2.36,.002,p)
        launch.add(chimes(89.,1476,.378,.92,-.13),-14.7,.028,-.39)
        launch.add(chimes(84.,769,.316,.72,.126),-17.1,.066,.58)
        launch.add(velvet('paper',13655,.274,.464,.42,-.57,True,160.,6821.),-16.5,.104,(-.43,.46))
    if v==2:
        launch.add(air0,-16.,.013,(p-.27,p+.096))
        launch.add(air1,-15.,.218,(-.25,p,.26))
        launch.add(skin,-13.6,.003,(p+.16,p-.13))
        launch.add(plip(72.,.727,.031),-2.1,.0,p)
        launch.add(soft_hit(53.,.117,.423),-6.8,.007,.071)
        launch.add(chimes(96.,1476,.168,.69,-.051),-14.8,.002,p)
        launch.add(chimes(77.,769,.498,.983,-.339),-12.1,.178,-.317)
        launch.add(chimes(84.,360,.312,.921,.146),-16.8,.258,.437)
    return scatter(launch.print(clip=.85),1,-14.)
def answer(v=0,p=.0):
    """Turn a physical press into one short interval."""
    voice=Layers()
    bright=v!=2
    voice.add(palm(12734,1.19,.062),-3.1,.0,p)
    voice.add(mic('keys',6937,1.48,.031,lo=1670.,hi=13240.),-6.5,.003,p-.036)
    if v==0:
        voice.add(plip(77.,.554,.027),-.9,.011,p+.03)
        voice.add(chimes(89.,1179,.187,.631,-.033),-12.4,.045,p+.172)
    elif v==1:
        voice.add(note_cloud(72.,.273,.53,.056,.0009,11,.38,.012),1.2,.007,p)
        voice.add(chimes(84.,769,.321,.79,-.063),-10.7,.048,p+.112)
    else:
        voice.add(plip(68.,-.619,.037),-.5,.005,p)
        voice.add(chimes(80.,1092,.213,.254,.082),-14.2,.019,p+.065)
    return scatter(voice.print(clip=.624),0,-14.)
def paperfold(style=0):
    sound=Layers()
    if style==0:
        sound.add(velvet('paper',13655,.395,.497,.26,-.64,True,198.,9130.),-2.3,.011,(-.29,.21))
        sound.add(velvet('silk',5969,.539,.356,.512,.59,False,389.,3250.),-6.9,-.067,(-.39,.53))
        sound.add(palm(12932,.718,.066),-2.1,.0,-.084)
        sound.add(note_cloud(60.,.246,.258,.059,.0024,4,.28,.036),-5.4,.017,.024)
    elif style==1:
        sound.add(velvet('silk',4675,.478,.341,.519,.38,True,231.,6300.),-5.3,-.087,(.31,-.282))
        sound.add(velvet('paper',8344,.258,.539,.414,-.18,False,258.,9601.),-1.,-.011,(.21,-.25))
        sound.add(plip(60.,-.43,.057),-6.,.017,.12)
        sound.add(mic('chime',1179,.161,.097,lo=1274.,hi=5681.),-14.7,.014,.15)
    else:
        sound.add(velvet('silk',6575,.319,.473,.55,-.25,False,196.,2971.),-7.2,-.036,(-.37,.19))
        for i,rate in enumerate([.781,.926,1.172]):
            sound.add(mic('paper',[13655,23675,2697][i],rate,.056,lo=287.,hi=6444.),-1.-i*.9,(i-1)*.067,-.273+i*.245)
        sound.add(note_cloud(68.,.199,.46,.046,.017,4,.54,.017),-4.1,.047,.03)
    return scatter(sound.print(clip=.77),1,-14.)
def demo_set(label,items,span=.451):
    clips=[]
    for y in items:
        sig=unit(as_mono(y.data),.80)
        clips.extend([sig,np.zeros(sec(span),'f4')])
    sample(label,np.concatenate(clips))
if __name__=='__main__':
    demo_set('act-a',[hover(i)for i in range(3)]+[answer(i)for i in range(3)])
    demo_set('act-b',[switch(time=.103),command(),*[phrase(i)for i in range(3)]])
    demo_set('act-c',[paperfold(i)for i in range(3)]+[wet(i)for i in (0,1,2)])

"""The dense moments are physical. Most independent label and cursor motion is silent."""
from pressure import *
def lightbed(ms,duration=.264,speed=.412,reverse=False,position=.48,bright=.36,direction=.38):
    target=velvet('silk',ms,duration,speed,position,direction,reverse,
                  226.+bright*211.,2748.+bright*6294.,1.77)
    return target
def seat(ms=13476,amount=.0):
    v=Layers()
    v.add(palm(ms,1.016-.312*amount,.061),-.38,.0,.14)
    v.add(keycap(1086,1.34,.042),-8.3,.002,.21)
    v.add(note_cloud(58.,.088,.321,.017,.0007,4,.264,.04),-13.,.001,.08)
    return scatter(v.print(clip=.617),0,-20.)
def ledge(roll=1.):
    """The curved aperture in the opening, tuned to the high answer in the hook."""
    b=Layers()
    b.add(lightbed(4675,.584,.261,True,.61,.138),-5.8,-.012,(.18,-.21,.39))
    b.add(lightbed(6575,.491,.352,False,.284,.672),-4.1,.053,(-.21,.22))
    b.add(airthin(.0,.326,.54,3570,.476,8478.),-12.,-.023,(.412,-.283))
    b.add(fine_edges('paper',[13655,23675,2697],.312,11,.413,-.37,14,.63),-9.83,.012)
    b.add(mouse_resonance(89.,.694,.81,.26,.127),-12.31,.016)
    b.add(chimes(96.,1179,.261,.78,-.19).reversed(),-12.74,-.034,.24)
    return scatter(b.print(clip=.311),1,-13.)
def openframe():
    r=Layers()
    # The mouse itself already clicked. A very short transmitted zip follows the frame.
    r.add(lightbed(7197,.187,.736,True,.43,.887),-3.1,-.005,(-.42,.482))
    r.add(velvet('paper',8344,.106,.958,.5,.316,False,2340.,12693.),-3.,.0,(.05,.68))
    r.add(chimes(96.,1476,.123,.81,.365),-14.74,.01,.183)
    r.add(note_cloud(72.,.136,.343,.023,.0051,12,.21,.023),-11.24,.006,.136)
    return scatter(r.print(clip=.493),0,-17.)
def savebadge():
    b=Layers()
    b.add(velvet('paper',9319,.148,.561,.435,.346,False,532.,10987.),-7.7,-.015,(-.29,.34))
    b.add(airthin(.0,.201,.52,5321,.591,5034.),-6.15,-.026,(-.19,.2))
    b.add(note_cloud(72.,.124,-.194,.024,.00162,7,.54,.017),-4.1,.002,-.231)
    b.add(mic('mouse',242,.923,.031,lo=1481.,hi=13460.),-1.,.0,-.191)
    return scatter(b.print(clip=.53),0,-16.)
def sumTone():
    b=Layers()
    b.add(velvet('silk',3570,.221,.483,.423,-.069,True,496.,6147.),-9.3,-.043,(-.21,.03,.19))
    b.add(palm(6222,.923,.065),-.31,.0,.16)
    b.add(mouse_resonance(72.,.778,.62,.228,.128),-6.74,-.001)
    b.add(chimes(96.,769,.234,.913,.081),-16.,.013,.213)
    return scatter(b.print(clip=.57),1,-18.)
def foldSound(v=0):
    """Source rows separate into six pairs. Twenty-four clicks would obscure the record.
    Three close pairs retain the keyboard texture before the same transient resonates.
    """
    s=Layers()
    pre=lightbed(5969,.526,.212,True,.621,.041,.533)
    s.add(pre,-8.13,-.319,(-.761,-.217,.16))
    s.add(fine_edges('paper',[13655,23675,21324],.644,16,.619,-.52,18,.61),-7.4,-.131)
    s.add(velvet('paper',13655,.528,.318,.57,-.487,True,361.,8172.,1.38),-4.9,-.173,(-.33,.16))
    # A small pitch and stereo progression, preserving the key attack throughout.
    for i,(frame,ms,key,pan) in enumerate([
        (-22,6214,65.,-.451),(-20,6937,72.,-.25),
        (-13,22894,72.,.41),(-10,17056,77.,.263),
        (-6,12654,80.,-.24),(-4,21530,84.,-.14)]):
        t=frame/60.
        hit=keycap(ms,1.323-.063*i,.037)
        contact=ringthrough(hit,key,.293,1.13,.37,-.216+i*.027)
        s.add(hit,-3.3-.91*i,t,pan)
        s.add(contact,-13.6+i*.596,t+.002)
    s.add(pleat(72.,-.118,.211),-.53,.0)
    s.add(mouse_resonance(77.,.727,1.5,.51,-.14),-10.,.02)
    s.add(chimes(96.,1476,.416,.769,-.02),-15.,.033,.29)
    s.add(velvet('silk',5321,.671,.342,.248,.42,False,652.,8744.,1.6),-10.72,.092,(.23,-.619,.34))
    s.add(fine_edges('chime',[1476,769,1179],.748,12,.226,-.393,21,.74,.46,-.58),-18.11,.287)
    return scatter(s.print(clip=.661),2,-14.)
def returnFoil(v=0,p=.06):
    r=Layers()
    r.add(lightbed(8029,.241,.611,False,.64,.423),-4.3,-.036,(.391,p))
    r.add(mic('paper',13655,.751,.053,lo=1277.,hi=7222.),-4.1,-.003,p)
    r.add(palm(12932,.961,.058),-.31,.0,p-.076)
    r.add(note_cloud(68.,.164,.42,.029,.00106,53,.38,.066),-9.7,.009,p*.76)
    return scatter(r.print(clip=.771),0,-18.)
def followglass():
    a=Layers()
    a.add(lightbed(7197,.739,.224,False,.404,.172),-4.8,-.205,(-.25,.236,-.17))
    a.add(velvet('silk',1493,.393,.451,.39,-.27,True,840.,7505.,1.52),-4.2,.194,(.42,.078,-.196))
    z=chimes(96.,1476,.452,.67,-.281)
    a.add(z,-5.7,-.217,(-.31,.18))
    a.add(z.reversed(),-6.22,.261,(.413,-.138))
    return scatter(a.print(clip=.266),2,-15.)
def friction():
    """Detents in a software resize, falling away to one isolated mouse release."""
    s=Layers()
    s.add(lightbed(5321,1.423,.187,False,.495,.16,-.452),-3.17,.003,(-.41,.349))
    s.add(airthin(.0,.551,.391,4675,.462,6418.),-12.3,.043,(-.17,.22))
    for i,(n,ms)in enumerate([(-29,21530),(-16,19555),(-5,6214),(3,6937),(10,1086),(19,12654),(31,22894)]):
        p=-.26+.512*i/6
        s.add(mic('keys',ms,.633+.049*i,.043,lo=669.,hi=7112.,overdrive=.91),-4.9+1.031*sin(i*1.77),n/60.,p)
        s.add(palm(12734,1.177,.043),-12.9,n/60.+.004,p+.03)
    return scatter(s.print(clip=.93),0,-13.)
def close_width():
    y=Layers()
    y.add(lightbed(4675,.714,.252,True,.471,.186,.29),-4.1,-.033,(.56,-.11,-.19))
    y.add(velvet('paper',2697,.187,.593,.33,.31,True,874.,7168.),-8.,.011,(.046,-.074))
    y.add(mic('palm',4028,.653,.103,lo=137.,hi=3348.),-.35,.017,-.053)
    y.add(soft_hit(53.,.158,.862),-9.13,.0,-.036)
    y.add(chimes(96.,1179,.317,.541,-.14).reversed(),-14.5,.006,-.089)
    return scatter(y.print(clip=.714),1,-12.)
def tap_up(first=True):
    s=Layers()
    if first:
        s.add(pleat(77.,.074),-.21,.0)
        s.add(chimes(96.,769,.362,.726,-.244),-11.35,.034,.267)
        s.add(mouse_resonance(84.,.978,.72,.421,.028),-11.92,.133)
        s.add(velvet('silk',6575,.359,.454,.34,.338,False,673.,9236.),-11.7,.069,(-.25,.34))
        s.add(fine_edges('chime',[1476,1246,769],.561,11,.351,-.473,37,.58,.41,-.32),-19.,.296)
    else:
        s.add(returnFoil(),-2.1,.03)
        s.add(tablet(0,.039),-.31,.0)
        a=mouse_resonance(72.,.968,.441,.246,.046)
        s.add(a,-8.1,.008)
        s.add(a.reversed(),-13.84,-.023)
    return scatter(s.print(clip=.673),2 if first else 1,-15.)
def shift_focus():
    s=Layers()
    deep=lightbed(4675,.574,.267,True,.585,.129,.312)
    s.add(deep,-5.22,-.037,(.38,-.31))
    s.add(velvet('silk',6575,.447,.514,.347,-.65,False,551.,8530.),-7.13,.039,(-.12,.47))
    a=mouse_resonance(72.,.614,.62,.316,.044)
    s.add(a.reversed(),-7.5,-.008)
    s.add(a,-5.4,.001)
    s.add(mic('mouse',242,.558,.061,lo=640.,hi=8341.),-1.6,.0,-.11)
    s.add(palm(12734,.72,.073),-.04,.006,-.019)
    s.add(chimes(89.,1179,.394,.43,-.11),-10.4,.067,.201)
    return scatter(s.print(clip=.458),2,-15.)
def caret_wing():
    s=Layers()
    s.add(airthin(.0,.448,.537,3570,.427,7811.),-8.3,-.043,(-.4,.252))
    s.add(velvet('silk',6475,.512,.285,.571,-.494,True,183.,4516.),-4.7,-.112,(-.57,.217))
    s.add(chimes(89.,769,.536,.813,.586).reversed(),-10.1,.027,(-.441,.219))
    s.add(mic('paper',2697,.673,.069,lo=2209.,hi=10686.),-4.6,.04,.173)
    s.add(fine_edges('chime',[1476,769,1179],.312,7,.394,.376,51,.392),-13.,.016)
    return scatter(s.print(clip=.716),1,-15.)
def closure():
    a=Layers()
    a.add(mic('mouse',242,.628,.061,lo=341.,hi=11673.),-.21,.0,.068)
    a.add(palm(12734,.713,.081),-2.41,.002,.039)
    a.add(soft_hit(53.,.185,.222),-8.47,.007,.026)
    a.add(mouse_resonance(72.,.728,.711,.466,.033),-6.74,.003)
    a.add(chimes(89.,1179,.289,.714,-.082),-15.31,.016,.144)
    return scatter(a.print(clip=.677),2,-15.)
def resolve():
    a=Layers()
    a.add(mic('keys',6214,1.122,.046,lo=930.,hi=12006.),-3.12,.0,.0)
    a.add(palm(12932,.843,.082),-3.14,.001,.012)
    a.add(mouse_resonance(65.,.819,.495,.581,.026),-5.11,.003)
    a.add(chimes(89.,1476,.422,.91,.029),-9.14,.032,.129)
    a.add(chimes(84.,769,.587,.672,.0),-12.76,.057,-.22)
    a.add(soft_hit(53.,.226,.667),-7.,.004,.012)
    return scatter(a.print(clip=.913),3,-13.7)

@dataclass
class Cue:
    frame:int
    ident:str
    action:str
    level:float
    sound:Sound
    group:str='contact'
    @property
    def start(self):return tick(self.frame)-self.sound.anchor
    def info(self):
        return dict(frame=self.frame,action=self.action,ident=self.ident,group=self.group,
                    level=self.level,start=self.start,anchor=self.sound.anchor,
                    length=self.sound.length,source=list(self.sound.source))
def sequence():
    # The authoring time base of every gesture is the actual sampled frame number.
    yield Cue(17,'enter','The cursor wakes the flat mark',-5.73,responsive(0,.14))
    yield Cue(73,'aperture','The six surfaces open around the first line',-13.31,ledge(),'movement')
    yield Cue(211,'side','The word Codex settles into the project sidebar',-14.72,seat(12932,.48))
    yield Cue(326,'annotate','Press Annotate',-3.19,switch(97,-.006,.973,.106,.183))
    yield Cue(345,'contour','Blue corners trace the browser selection',-14.72,openframe(),'movement')
    yield Cue(394,'mark','Click the mark to comment',-4.12,switch(97,-.208,1.083,.076,.241))
    yield Cue(405,'pin','A single numbered comment opens',-12.14,answer(1,-.218))
    room()
    yield Cue(431,'compose','Type Make it bloom on hover.',-5.94,keys_dry(0),'typing')
    yield Cue(529,'save','Save the comment',-5.14,command(6214,-.14))
    yield Cue(545,'handoff','The blue one reaches the composer',-11.14,savebadge())
    yield Cue(549,'reply','Type Apply this.',-6.21,keys_dry(1),'typing')
    yield Cue(635,'apply','Press Send',-3.18,switch(97,.011,.907,.113,.39))
    yield Cue(649,'plus','The up arrow becomes the added line count',-9.78,sumTone())
    yield Cue(722,'opening','Open the two changed files',-11.53,aircross(0),'movement')
    yield Cue(957,'fold','The added source lines fold into the live mark',-6.21,foldSound(),'movement')
    yield Cue(1056,'exit','Leave the symbol and return to the desktop',-11.31,returnFoil(0,-.139))
    room()
    yield Cue(1184,'show','Hover over the mark in the browser',-8.43,responsive(2,.243))
    yield Cue(1260,'follow','The light follows the pointer across the open mark',-18.47,followglass(),'movement')
    yield Cue(1352,'close','The pointer leaves and the mark closes',-13.62,returnFoil(0,.16))
    yield Cue(1420,'focus','Focus the follow-up field',-5.79,switch(97,-.318,1.122,.094,.224))
    yield Cue(1457,'tapmsg','Type On tap, too.',-6.59,pressure_phrase(),'typing')
    yield Cue(1543,'send','Send the follow-up',-5.66,command(21530,.08))
    yield Cue(1636,'changed','Open the updated source',-5.17,switch(97,-.41,.917,.097,.21))
    room()
    yield Cue(1694,'grip','Grab the browser divider',-6.71,switch(97,-.196,.914,.0,.279))
    yield Cue(1738,'travel','The divider crosses the new click handler',-14.08,friction(),'movement')
    yield Cue(1786,'drop','Release the divider',-5.88,switch(242,.249,1.091,.0,.211))
    yield Cue(1877,'narrow','The narrow page comes into focus',-12.04,close_width(),'movement')
    yield Cue(1928,'touch','Touch the closed symbol',-8.31,tablet(0,.082))
    yield Cue(1937,'engage','Release to open the touch version',-5.28,tap_up(True))
    yield Cue(2044,'script','The click handler comes into focus in the glass',-9.27,shift_focus())
    yield Cue(2118,'release','Pull back from the reflected line',-15.67,aircross(1),'movement')
    yield Cue(2201,'retouch','Touch the open symbol again',-10.43,tablet(2,.067))
    yield Cue(2211,'shut','Release to close the touch version',-6.53,tap_up(False))
    room()
    yield Cue(2349,'field','The composer rises from the finished page',-15.16,aircross(2),'movement')
    yield Cue(2439,'return','Focus the composer again',-4.29,switch(97,-.219,1.04,.086,.173))
    yield Cue(2486,'sweep','The insertion point turns toward the underscore',-10.66,caret_wing(),'movement')
    yield Cue(2503,'icon','The caret settles into the app icon',-7.06,closure())
    yield Cue(2556,'name','The Codex name joins the app icon',-10.52,resolve())
def write_bank():
    folder=CACHE/'gestures'
    folder.mkdir(exist_ok=True)
    metadata=[]
    signals={}
    total=0
    for cue in sequence():
        y=sided(cue.sound.data)
        p=folder/(cue.ident+'.npy')
        assert len(y)>0 and np.isfinite(y).all(),cue
        assert cue.ident not in signals
        np.save(p,y,allow_pickle=False)
        signals[cue.ident]=p
        metadata.append({**cue.info(),'sha256':sign(p)})
        total+=p.stat().st_size
    save(folder/'directions.json',metadata)
    print('sampled gestures',len(metadata),'bytes',total,flush=True)
    return metadata
if __name__=='__main__':write_bank()

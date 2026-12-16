"""Spot every audible gesture against the frame where it actually makes contact."""
from acoustics import *
from opening import FIRST_TAPS
from approval import CHOICE, NEXT_TAPS
from bounds import candidate,RUN
from turn import rotation

def inverse(f,start,end,v):
    a,b=start,end
    for _ in range(18):
        t=(a+b)*.5
        if f(t)<v:a=t
        else:b=t
    return (a+b)*.5

FIRST_STOP=next(f for f in range(1443,1490) if candidate(f)<=0.)
LAST_STOP=next(f for f in range(1564,1618) if candidate(f)>=1.)

def enter_record(F):
    # On opposite sides, short brushes score the waveform passing the optical axis.
    F.air(15,102,(102,255),.83,-23.,(-.62,-.09),low=7400.,high=670.,verb=.13)
    F.air(22,1194,(240,205),1.04,-24.5,(.63,.19),flip=True,low=6800.,high=980.,verb=.14)
    F.note(15,740.,-27.,-.22,.21,.067,.69,.22,verb=.22)
    F.air(70,4802,(236,187),1.33,-18.5,(-.4,.15),flip=True,low=5900.,high=241.,verb=.24)
    F.lay(74.,tension(.178,.063,140.,308.),-25.,pan=(.19,.0),anchor=clip_samples(.178))
    F.ratchet(75,0,-12.1,.0,.78,'The two banks of peaks close over the name.')
    F.note(75,987.77,-21.5,.04,.122,.11,.73,.11,verb=.16)
    F.thump(75,61.74,-20.,.31,verb=.073)
    F.air(85,1733,(75,111),1.3,-24.,(.0,-.31),tag='2668',high=730.,low=11600.)
    F.note(88,493.88,-22.7,.16,.193,.165,.71,.42,verb=.25)
    F.air(160,600,(169,233),1.27,-21.,(.36,-.11),tag='0785',flip=True,high=350.,low=5700.,verb=.11)
    F.note(164,246.94,-24.,-.1,.21,-.087,.54,verb=.19)

def typing(F,frames,first=True):
    # The paper-thin upstroke of some keys already contains the next movement.
    # Leave that attack alone, so the fingers don't become a continuous rattle.
    accents=(0,2,4,5,7,9,10,12,14,16,17,19,21,23,25) if first else (0,1,3,5,7,8,10,12,14)
    pattern=(0,2,4,6,9,7,5,13,3,1,12,5,2,4,11)
    pitches=(1.03,1.22,.91,1.08,1.24,1.15,.88,1.17,.98,1.2,.875,1.05,1.17,.97,1.01)
    gains=(-16.8,-21.,-20.,-22.,-18.,-21.7,-20.3,-17.2,-19.8,-21.3,-17.7,-20.,-18.,-20.4,-15.6)
    n=len(accents)
    for i,k in enumerate(accents):
        q=i if first else 14-i
        t=frames[k]
        pan=lerp(-.245,.19 if first else .04,i/max(1,n-1))
        name=None
        if i==n-1:
            name='The first request is fully typed.' if first else 'The follow-up asking for edge tests is complete.'
        gain=gains[q]+(1.8 if first else .25) if i!=n-1 else (-11.95 if first else -14.5)
        F.key(t,pattern[q],gain,pan,pitches[q]*(1. if first else .953),name,body=1. if i in (0,n-1) else .0)
    if first:
        F.air(234,364,(83,123),1.54,-21.,(.1,.38),high=1020.,low=6900.,verb=.12)

def release_to_editor(F):
    F.return_key(292,6,-13.1,.24,'Return sends the waveform request.')
    F.air(308,1007,(228,165),.99,-23.,(.38,.17),tag='1106',flip=True,high=465.,low=5800.)
    F.lay(317,tension(.19,.084,249.,739.),-27.,(.31,.09),anchor=clip_samples(.19),verb=.22)
    F.ratchet(319,10,-13.7,.11,1.46,'The insertion point catches on the player ruler.')
    F.note(320,740.,-18.1,.095,.202,.096,.76,.25,verb=.26)
    F.air(334,1759,(176,215),1.1,-19.8,(.08,-.5),tag='0785',high=135.,low=6550.)
    F.air(336,2590,(154,194),1.13,-24.5,(.04,.49),high=261.,low=4800.)
    F.thump(339,92.5,-23.9,.26,verb=.08)

def read(F):
    F.mouse(397,False,-13.6,.165,.82,'The pointer reaches the playing waveform.')
    F.mouse(404,True,-21.2,.08,1.23)
    # Derive a faint ratchet from actual angles. The dense middle of the move
    # should be heard as a single short texture.
    for i,angle in enumerate([8.,16.,27.,41.,57.,71.,82.,88.]):
        t=inverse(rotation,400.,436.,angle)
        u=angle/90.
        F.ratchet(t,i+1,-22.3+2.7*sin(pi*u),lerp(.43,-.42,u),lerp(.83,1.58,u))
    F.air(419.,269,(146,181),.8,-21.4,(.62,-.63),low=6800.,high=270.,verb=.15)
    F.thump(422,110.,-22.,.19,pan=-.11)
    F.key(444,13,-15.1,-.17,.94,'The waveform strokes resolve into rows of code.')
    F.note(445,369.99,-22.3,.15,.14,.11,.73,.45,verb=.17)
    F.air(533,5466,(222,157),1.26,-23.,(.17,-.11),tag='0785',flip=True,low=4900.,high=439.)
    F.mouse(552,False,-14.6,-.275,.95,'Claude finishes reading player.js.')
    F.note(552,493.88,-22.4,-.23,.147,.05,.80,.24,verb=.19)
    F.mouse(596,True,-16.3,.02,.99,'Claude finishes reading waveform.js.')
    F.note(596,739.99,-21.9,.065,.185,.05,.79,.24,verb=.23)
    F.air(620,328,(255,314),1.22,-22.3,(.21,-.19),tag='1800',high=111.,low=3800.)

def edit(F,opening='legacy'):
    F.air(667,2147,(291,185),.78,-25.,(-.5,.24),flip=True,high=293.,low=3700.)
    F.lay(693,tension(.264,.128,156.,61.74),-24.,(.38,-.16),anchor=clip_samples(.264),verb=.103)
    F.ratchet(699,2,-14.9,-.08,.72,'The source opens below the preview call.')
    F.thump(699,61.74,-17.2,.28,verb=.09)
    if opening=='legacy':
        F.air(715,366,(154,178),.93,-24.7,(-.52,.46),tag='2668',high=474.,low=5600.,verb=.17)
        F.note(736,246.94,-22.5,.19,.218,.221,.66,.54,verb=.18)
    else:
        from cavity import score_slit
        score_slit(F,opening)
    F.air(751,3890,(276,214),.99,-23.5,(.32,-.17),low=7900.,verb=.12)
    F.air(848,464,(142,193),1.23,-21.,(.37,-.3),tag='0785',flip=True,high=180.,low=6300.)
    F.key(855,3,-14.7,-.35,.88,'The proposed seek call settles in the added line.')
    F.note(856,493.88,-21.7,-.31,.153,.075,.62,.22,verb=.2)
    F.mouse(861,True,-23.,.11,.94)
    # Leave the visual focus pull and the following cut completely silent.
    F.return_key(CHOICE,7,-13.8,-.17,'The user approves the edit once.')
    F.ratchet(CHOICE+6.,9,-21.9,-.12,1.04)
    F.note(CHOICE+3.,246.94,-23.7,-.12,.224,.062,.61,.62,verb=.27)
    F.air(1178,3305,(207,316),1.16,-24.,(-.13,.14),high=531.,low=4100.,verb=.13)

def checks(F):
    typing(F,NEXT_TAPS,False)
    F.return_key(1313,4,-15.,.0,'Return sends the request to test both ends.')
    F.ratchet(1323,5,-22.8,-.19,1.16)
    F.key(RUN,5,-15.1,-.28,.815,'The user allows the test command.')
    F.note(RUN,369.99,-23.2,-.18,.13,.17,.62,.72,verb=.19)
    F.air(1413,1955,(206,169),1.04,-23.,(-.27,.1),flip=True,low=4700.,high=448.,verb=.106)
    F.mouse(1443,False,-18.,-.29,.86)
    for i,(t,p,r,stmt) in enumerate([
        (FIRST_STOP,-.43,246.94,'The drag before the track stops at zero.'),
        (1543,.0,369.99,'The playhead reaches the halfway test point.'),
        (LAST_STOP,.43,493.88,'The far edge stops the final test drag.')]):
        F.air(t-5.,4020+i*123,(112,107),1.03,-26.,(.0,p),high=495.,low=4500.,verb=.09)
        F.ratchet(t,(3,6,10)[i],-15.15,p,.81+i*.17,stmt)
        F.note(t,r,-19.2+i*.72,p,.205+i*.019,.091,.76,.43,verb=.29)
        F.note(t+.4,r*2.008,-25.1,p*.68,.122,.009,.61,.22,verb=.22)
        F.thump(t,82.4+i*14.,-23.,.151,pan=p,verb=.07)
    F.mouse(1620,True,-21.,.39,1.1)
    F.key(1666,5,-17.,-.16,.93,'The terminal reports three passing tests.')
    F.note(1666,440.,-21.8,-.1,.276,.055,.73,.25,verb=.255)
    F.note(1666.78,659.26,-24.8,.13,.24,.046,.73,.235,verb=.255)
    F.air(1721,328,(270,266),.97,-23.5,(-.18,.16),tag='1800',flip=True,high=172.,low=4900.,verb=.15)

def result(F,song):
    F.mouse(hit(64),False,-12.2,.0,.85,'The player starts the five-bar excerpt.')
    F.mouse(hit(64)+8,True,-20.4,.0,1.04)
    # No extra top line over the source's "yeah". Directly check the midpoint
    # of the unretimed take on both passes through the player.
    for i,(b,s) in enumerate([(71,'The playhead reaches the pickup.'),(79,'The same pickup plays again after the rewind.')]):
        ix=round(SR*sec(515.))
        snip=song[ix-ms(43):ix+ms(115)]
        F.remember(hit(b),s,snip,ms(43),'Miami Spice')
    F.mouse(hit(PULL),False,-12.1,.18,.89,'The pointer grabs the playhead.')
    F.thump(hit(PULL),91.,-22.6,.176,pan=.15)
    # The record makes its own sound in the reversal. Nothing additional between
    # the grip and its release once the light press has died away.
    F.mouse(hit(LET_GO),True,-12.6,-.36,.88,'The playhead is released and normal playback resumes.')
    F.note(hit(LET_GO),369.99,-24.5,-.35,.097,.113,.58,.61,verb=.12)
    F.air(2310,328,(313,281),.84,-19.8,(-.18,.25),tag='1800',high=184.,low=5900.,verb=.32)
    F.thump(2314,92.5,-20.4,.318,pan=.14,verb=.13)
    F.air(2362,4170,(182,340),.79,-23.8,(.48,-.33),flip=True,high=511.,low=6100.)
    F.air(2499,5691,(258,324),.89,-23.9,(-.52,.0),flip=True,low=5600.,high=211.,verb=.24)
    F.air(2510,4802,(216,226),1.23,-23.1,(.44,.0),low=7400.,high=1311.,verb=.24)
    F.ratchet(2544,7,-21.9,-.13,1.1)
    F.note(hit(88),440.,-23.,-.07,.42,.015,.71,.23,verb=.35)
    F.note(hit(88),659.26,-25.,.09,.34,.026,.64,.0,verb=.37)
    ix=round(SR*sec(384.))
    F.remember(hit(88),'The product name resolves beside the mark.',song[ix-ms(5):ix+ms(89)],ms(5),'Miami Spice')

def design(song,opening='legacy'):
    F=Foley()
    enter_record(F)
    typing(F,FIRST_TAPS)
    release_to_editor(F)
    read(F)
    edit(F,opening)
    checks(F)
    result(F,song)
    print('stops',FIRST_STOP,LAST_STOP)
    return F


"""Editorial gestures for the second half of the same exchange."""
from soundtrack import *

def reply_pair():
    # The day arrives from slightly left and the time from the right.
    a=compact_voice('c',10,69.,1.).pan(-.19).offset(-.276).level(-7.3)
    b=compact_voice('c',11,76.,1.).pan(.19).offset(-.134).level(-6.1)
    phrase=address('b',74.,8,False,.091,-5,-16.)
    base=nudge(197.,.154,.013,1.22).level(-6.8)
    return layers(a,b,base,phrase)

def answer_motion():
    # Track the right-to-left edge without doubling the song's incoming bell.
    air=wind(.31,.44,
        ((-.31,4270.),(-.1,2482.),(.051,1344.),(.35,386.)),
        ((-.31,0.),(-.114,.34),(.009,1.),(.166,.25),(.44,0.)),
        ((-.31,.57),(-.11,.29),(.075,-.25),(.334,-.32)),224,.81,.86)
    low=voiced(.198,.37,
        ((-.198,186.),(-.057,254.),(.058,301.),(.30,210.)),
        ((-.198,0.),(.016,1.),(.14,.41),(.37,0.)),272,.73)
    return layers(air,low.level(-4.3))

def short_entry(number,bright=.50):
    hit=move_key(number,bright,7200.)
    stroke=move_key(number+3,bright*.65,6600.).level(-4.4).offset(.0047)
    body=excite(hit,69.,.12,.025,.25,.125).level(-13.)
    return layers(hit,stroke,body)

def check_request():
    # Three controlled attacks. They describe a short phrase without imitating every key.
    a=short_entry(7,.47).offset((1330.-1357.)/60.).level(-3.4).pan(-.093)
    b=short_entry(14,.64).offset((1343.-1357.)/60.).level(-5.4)
    c=compact_voice('b',1,76.).pan(.12)
    return layers(a,b,c,echo(c,.041,-15.,.26))

def broad_reveal():
    # The polarity edge moves from left to right with the date stationary.
    channel=wind(.517,.245,
        ((-.517,310.),(-.28,645.),(-.075,1900.),(.027,3220.),(.235,6510.)),
        ((-.517,0.),(-.344,.1),(-.172,.38),(-.054,1.),(.012,.71),(.124,.24),(.238,0.)),
        ((-.517,-.70),(-.173,-.49),(-.019,-.088),(.106,.48),(.216,.64)),62,.76,1.15)
    sustain=voiced(.372,.268,
        ((-.372,186.),(-.154,242.),(-.066,310.),(.133,459.)),
        ((-.372,0.),(-.21,.34),(-.055,1.),(.078,.21),(.268,0.)),58,.74)
    shine=soft_key(19,.56,69.,-15.).level(-5.2)
    return layers(channel.level(-.9),sustain.level(-4.2),shine)

def center_buttons():
    rise=wind(.243,.228,
        ((-.243,510.),(-.094,1153.),(.016,1610.),(.189,361.)),
        ((-.243,0.),(-.138,.32),(.009,1.),(.165,.23),(.22,0.)),
        ((-.243,.19),(.018,-.054),(.228,-.145)),91,.53,.96)
    ink=voiced(.21,.19,
        ((-.21,355.),(.0,196.),(.162,146.)),
        ((-.21,0.),(.018,1.),(.182,0.)),68,.48)
    return layers(rise,ink.level(-3.9))

def manual_pair():
    # Both attacks are sections of one physical press recording, separated so the
    # actual release sits seven video frames after the downstroke.
    dry=press_field(False)
    dry_up=press_field(True)
    bright=dry.band(1250.,6800.,1).to(-6.5)
    bloom=dry.speed(.672).band(180.,1820.,2).to(-7.2)
    base=nudge(178.,.084,.008,1.46).to(-11.5)
    release_res=dry_up.speed(.83).band(242.,2940.).to(-8.1)
    click=layers(dry,bright,bloom.offset(.0009),base).pan(-.2)
    lift=layers(dry_up,release_res.offset(.0014)).pan(-.19)
    return click,lift

def sent_sound():
    first=compact_voice('d',10,79.)
    second=compact_voice('b',17,72.).offset(.113).level(-1.9)
    chord=excite(second,67.,.304,.073,.22,.11).level(-17.8)
    return layers(first,second,chord)

def accumulate():
    # Onsets follow the visible first fully formed compact row for each reply.
    f=(2168,2178,2193,2203,2211,2218,2225,2233)
    hits=[]
    for i,frame in enumerate(f):
        rate=(.43,.50,.55,.49,.61,.58,.67,.75)[i]
        level=(-6.,-5.,-4.8,-2.8,-3.3,-1.7,-2.5,-1.4)[i]
        x=soft_key(8+i,rate,60.+i*2,-16.2)
        hits.append(x.level(level).offset((frame-2233)/60.).pan(-.19+.055*i))
    brush=wind(1.02,.459,
        ((-1.02,239.),(-.54,484.),(-.074,1228.),(.182,1990.),(.412,1200.)),
        ((-1.02,0.),(-.53,.17),(-.082,.77),(.03,1.),(.23,.18),(.43,0.)),
        ((-1.02,-.17),(.1,.095),(.4,.26)),214,.62,.86)
    return layers(*hits,brush.level(-5.2))

def closing_signature():
    # Return the opening two touches. The song has its own cadence, so the tag is dry.
    a=compact_voice('b',5,64.).pan(-.057)
    b=compact_voice('c',10,69.).level(-.48).offset(.119).pan(.08)
    air=excite(b,69.,.281,.061,.16,.07).level(-15.4)
    return layers(a,b,air)

def whole_score():
    tr=opening_fx(CueTrack(),'b',True)
    tr.add(789,'Friday and the time form a single answer.',reply_pair(),
                     -8.7,'bot',length=230,before=295)
    tr.add(852,'The reply opens onto white.',answer_motion(),
                     -12.7,'width',length=212,before=146)
    tr.add(1125,'Grok Bot is mentioned again.',
           layers(address('b',69.,14,True,.078,5,-18.).pan(-.14),
                  nudge(173.,.124,.011,1.52).level(-7.3)),-9.6,'bot',length=196)
    tr.add(1261,'The second reply field makes room for more text.',
           short_entry(4,.436).pan(.09),-13.6,'type',length=93)
    tr.add(1357,'The request ends with Ask me first.',check_request(),
                     -9.8,'type',length=131,before=489)
    send=layers(short_entry(17,.44).pan(.13),nudge(241.).level(-9.))
    tr.add(1457,'The email request is submitted.',send,-8.25,'type',length=137)
    tr.add(1504,'The agreed date becomes the proposed email.',
           compact_voice('b',13,69.).pan(-.04),-11.8,'bot',length=127)
    tr.add(1688,'The approval crosses the email body.',
           broad_reveal(),-12.5,'width',length=227,before=245)
    tr.add(1867,'The three real approval options come forward.',
           center_buttons(),-14.4,'width',length=184,before=108)
    click,lift=manual_pair()
    tr.add(1997,'The requester presses Allow once.',click,-6.25,'decision',length=93,before=12)
    tr.add(2004,'The requester releases the button.',lift,-11.2,'decision',length=87,before=12)
    tr.add(2044,'The sent confirmation becomes clear.',sent_sound(),-9.75,'bot',length=240)
    tr.add(2233,'The original question rejoins all its replies.',
           accumulate(),-10.3,'thread',length=253,before=445)
    tr.add(2531,'The sender name reaches the middle of the screen.',
           closing_signature(),-12.3,'bot',length=239)
    return tr

def trials_tail():
    src,_=sf.read(AUD/'score-a.wav',dtype='float32')
    tr=whole_score()
    y=tr.mix()
    monitor=src+y*np.float32(gain(-3.21))
    monitor/=max(1.,np.max(np.abs(monitor))/.90)
    print('events',len(tr.items),'raw effects energy',round(energy(y),2),
          'music',round(energy(src),2),'peak',np.max(np.abs(y)))
    sf.write(AUD/'whole-first.wav',monitor,R,'PCM_24')
    sf.write(AUD/'whole-effects.wav',y,R,'PCM_24')
    for ev in tr.sorted():
        core=ev.clip.part(-.04,.094).y
        start=max(0,ev.at-duration(.04))
        bed=src[start:start+len(core)]
        print(ev.frame,ev.group,round(dbsample(ev.clip.peak),2),
              'relative',round(energy(core)-3.21-energy(bed),2))
if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()

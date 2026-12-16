"""All frame numbers refer to the first audible attack of an action."""
from impression import *
from chordtail import ghost
from pathlib import Path
import pyloudnorm as pyln
import argparse

SCENE_LEVEL=[
    # The first guitar is much quieter than the horn section.
    (0.,-2.25),(1.2,-2.36),(6.45,-2.45),(7.53,-3.94),(8.61,-4.36),
    (10.02,-4.21),(11.74,-4.08),(14.6,-4.17),(15.26,-4.53),
    (16.15,-3.73),(17.65,-4.02),(18.07,-5.65),(18.91,-5.76),
    (19.34,-3.87),(19.78,-3.82),(20.29,-5.63),(20.94,-5.29),
    (21.39,-4.09),(22.55,-4.13),(23.10,-4.10),(24.5,-4.34),
    (24.97,-4.98),(26.53,-4.64),(27.13,-4.91),(27.93,-4.67),
    (28.86,-5.02),(30.62,-4.82),(32.43,-5.63),(32.89,-4.92),
    (34.98,-4.74),(36.62,-5.14),(37.38,-4.81),(39.55,-5.19),
    (40.25,-5.93),(41.32,-5.82),(41.89,-5.12),(42.57,-4.87),
    (42.79,-4.75),(43.62,-3.57),(44.72,-3.57),(45.,-4.14)]
TAKE=1
VOICE=0
PENCIL_TAKE=0
MIX_LUFS=-14.5
CEILING=-2.24

def work(voice=VOICE,tail=5):
    q=Timeline()
    # A quiet, typed pickup. Leave the first unaccompanied guitar lick clear.
    q.spot(1,'The insertion point opens',start_mark(),-19.35,room=.32)
    q.spot(9,'The impressions meet inside Talk',speak(1,voice),-19.73,room=.31)
    type_group=assemble(*[(d,g,stamp_key(sp).balance(-17.)) for d,g,sp in
                            ((.0,.0,1.076),(54.,-3.1,1.28),(119.,-2.67,1.31),(166.,-5.,1.62))])
    q.spot(43,'Type lands at the moving caret',type_group,-20.71,.19,room=.21)
    q.spot(119,'The ink blade turns the line over',feather(0),-20.28,room=.12)
    # The accents inside huddle are visible only. They sound when the call opens.
    q.spot(232,'Mae speaks on the left',speak(0,voice),-18.45,room=.23)
    q.spot(246,'Ravi answers on the right',speak(1,voice),-18.66,room=.21)

    # Seven intentional presses. The two shorter menu gestures stay below the voice.
    for i,(f,action,amp,p) in enumerate((
        (350,'Click the headphones in the channel',-18.7,.16),
        (456,'Select the AI notes control',-20.92,-.10),
        (490,'Choose Start AI notes',-21.51,-.08),
        (544,'Confirm Start for everyone',-18.5,.19),
        (1020,'Choose the screen share pencil',-18.73,.27),
        (1467,'Leave the huddle',-19.46,.17),
        (1949,'Open the notes in the huddle thread',-17.26,.12),
    )):
        q.spot(f,action,presskey(i),amp,p,room=.14)

    q.spot(387,'Ravi joins Mae in the huddle',speak(1,voice),-21.08,room=.19)
    q.spot(552,'The status changes to AI notes on',tongue(0,voice,64.,.57,.79),-20.14,-.11,room=.25)
    # Two acoustic lines wind themselves into two covers.
    q.spot(632,'Mae sends the warm pulse',speak(0,voice),-17.98,room=.16)
    q.spot(647,'Ravi sends the cool pulse',speak(1,voice),-17.52,room=.17)
    q.spot(691,'Warm ridges begin to turn',grains(21,.659,1),-24.65,room=.082)
    q.spot(710,'The blue artwork curls inward',feather(1),-20.17,room=.23)
    q.spot(749,'The two covers settle side by side',rotation(4),-21.41,.03,room=.14)
    # Let the question keep its full air before turning to the screen.
    q.spot(894,'The same pair enters the screen share',feather(3),-19.88,room=.16)
    q.spot(1053,'The first D draws itself',clip('pencil_write',33.,287.,1.34,
           (470.,7410.),7.,37.),-25.14,-.23,room=.11)
    q.spot(1086,'Loop once around the blue cover',drawline(PENCIL_TAKE),-21.31,room=.123)
    q.spot(1198,'The two ends of the annotation unfold',slip(),-20.45,room=.156)
    # Direction is reversed on the second audible exchange. Now Ravi proposes,
    # Mae answers. Each contour has its own pressure and diminishing response.
    q.spot(1228,'Ravi says Blue',speak(1,voice,'long'),-17.37,room=.26)
    q.spot(1258,'Mae agrees',speak(0,voice,'long'),-17.53,room=.28)
    q.spot(1382,'Ravi leaves the call',tongue(1,voice,52.,.37,.68),-22.19,.17,room=.14)
    # The horn's own attack lands on decision at 1500. No extra hit there.
    q.spot(1548,'The printed texture travels across decision',grains(18,.612),-23.35,room=.066)
    q.spot(1622,'A fresh strip of ink reveals Slack AI',feather(4),-19.93,room=.23)
    sheet=assemble((0.,-1.42,feather(5).balance(-17.)),
                   (131.,-3.51,feather(2).balance(-17.)),
                   (245.,-5.22,feather(6).balance(-17.)))
    q.spot(1740,'Sheets open as notes becomes next steps',sheet,-20.33,room=.12)
    q.spot(1851,'The thread rises below the words',feather(1),-21.53,room=.137)
    q.spot(1878,'The notes land in the thread',stamp_key(.804),-19.76,.06,room=.14)
    # The notes hand off an assignment to an absent channel member.
    q.spot(1961,'The notes open on a page',feather(0),-21.45,room=.19)
    q.spot(2117,'Mae passes the orange ridge to Kit',speak(0,voice),-18.58,room=.13)
    q.spot(2159,'Ravi passes the blue ridge to Kit',speak(1,voice),-18.34,room=.14)
    q.spot(2209,'Kit receives the written decision',speak(2,voice),-17.83,room=.165)
    q.spot(2281,'The line about sending the cover lifts',feather(2),-21.49,room=.14)
    q.spot(2334,'Print is stamped into the new line',stamp_key(.729),-19.02,.16,room=.18)
    # The first pressure reaches the right hand edge at frame 2387.
    for i,(f,label,g,p) in enumerate((
        (2387,'The press engages under print',-17.32,.15),
        (2415,'The remaining process inks roll on',-22.41,-.08),
        (2447,'Paper feeds through the turning rollers',-17.67,-.12),
        (2475,'The print slips free at its crop marks',-17.29,.04),
    )):
        q.spot(f,label,rotation(i),g,position=p,room=.22)
    q.spot(2549,'The cover comes up to the title',feather(6),-20.93,room=.166)
    # The two voices briefly rebound from the last brass note.
    ghost(q,tail)
    return q

def music():
    base,_=track(TAKE)
    # A little more of the guitar's body, then two short pockets for small gestures
    # under the louder horns. Keep the unaccompanied bongo stop as played.
    contour=knots([(0.,1.26),(7.7,1.26),(8.54,.6),(9.05,.08),
                   (16.,.08),(23.26,.41),(24.65,.18),(25.,-.36),(32.11,-.36),
                   (32.37,-1.62),(32.72,-1.41),(33.01,-.36),(42.49,-.36),
                   (42.78,-.31),(42.98,-.84),(43.32,-.88),(43.64,.09)])
    return base*db((knots(SCENE_LEVEL)+contour)[:,None])

def integrated(x):
    return float(pyln.Meter(SR).integrated_loudness(x))

def oversampled(x,block=48):
    # Fourfold check with two milliseconds of overlap around chunk boundaries.
    x=np.ascontiguousarray(x,dtype='float32')
    assert len(x)%block==0
    n=len(x)
    levels=np.empty(n//block,'float32')
    for start in range(0,n,SR*2):
        stop=min(n,start+2*SR)
        a=max(0,start-96);b=min(n,stop+96)
        z=signal.resample_poly(x[a:b],4,1,axis=0,window=('kaiser',8.6))
        z=z[4*(start-a):4*(stop-a)]
        levels[start//block:stop//block]=np.max(abs(z).reshape(-1,4*block*2),axis=1)
    return levels

def master(x,target=MIX_LUFS,ceiling=CEILING):
    original=integrated(x)
    gain=target-original
    input_peaks=db_amp(oversampled(x))
    adjust=np.maximum(0.,input_peaks+gain-ceiling)
    # A transparent, linked, protective gain ride, with 4 ms lookahead.
    adj=ndimage.maximum_filter1d(adjust,43,origin=17)
    adj=np.maximum(ndimage.gaussian_filter1d(adj,3.),adjust)
    env=np.interp(np.arange(len(x))/MS-.5,np.arange(len(adj)),adj).astype('float32')
    out=x*db(gain-env[:,None])
    result=integrated(out)
    peak=db_amp(oversampled(out).max())
    receipt=dict(target=target,unadjusted=original,applied_gain=gain,
            ceiling=ceiling,pre_gain_peak_db=fstr(input_peaks.max()),
            max_reduction_db=fstr(max(adj)),reduction_over_point1_ms=int((adj>.1).sum()),
            resulting_loudness=result,resulting_dbtp=fstr(peak))
    return out,receipt

def compose(voice=VOICE,name='score'):
    guard.budget(D,10)
    q=work(voice)
    cache=D/'cache'
    mix=music()
    raw=mix+q.sum()
    print('Music LUFS',integrated(mix),flush=True)
    y,receipt=master(raw)
    print(receipt,flush=True)
    sf.write(cache/(name+'.wav'),y,SR,subtype='PCM_24')
    events=[e.fields() for e in q.ordered()]
    manifest=dict(voices=voice,tail=5,sample_rate=SR,events=events,sources=q.manifest(),
                  mix=receipt,passage=TAKE,levels=SCENE_LEVEL,hash=digest((cache/(name+'.wav')).read_bytes()))
    (cache/(name+'-ledger.json')).write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    if name=='score':
        c=[e.tag() for e in q.ordered()]
        (D/'cues.json').write_text(json.dumps(c,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return q,receipt
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--voice',default=VOICE,type=int)
    ap.add_argument('--name',default='score')
    args=ap.parse_args()
    compose(args.voice,args.name)

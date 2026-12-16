"""Audio versus picture using the decoded export and known, isolated sound sources.
The action describes a visual contact. A positive measured delay is a later sound.
"""
from score import *
import json
WRITEBYTE=sys.dont_write_bytecode
sys.dont_write_bytecode=True
try:
    sys.path.insert(0,str(D.parents[1]/'cinetic-studio'/'scripts'))
    import stage
finally:sys.dont_write_bytecode=WRITEBYTE
assert stage.RATE==SR
# Source coordinates are in the original recordings. Track beat 0 is .345 seconds.
EVENTS=[
(28,'The hammer strikes the red enamel for the first time','bell',FIRST),
(43,'The spring returns for the second physical strike','bell',SECOND),
(180,'The trim head leaves the left handle and previews one strike','preview',.66),
(217,'The red F4 key compresses as its clapper lands','key',65),
(255,'The pink key answers a fourth above on B♭4','key',70),
(293,'The blue D5 completes the ascending line','key',74),
(331,'The three keys play B♭ major together','music',8),
(388,'All three keys change to A4, D5 and F5','music',9.5),
(426,'A repeated D minor chord launches the arrangement','music',10.5),
(483,'The first D minor group in bar two fills with color','music',12),
(540,'The fifth stack of three notes sounds','music',13.5),
(577,'The sixth stack lands as the score starts to curl','music',14.5),
(596,'The first short C chord lights on the curved strip','music',15),
(615,'The second C chord closes the printed pattern','music',15.5),
(634,'The beater hits the skin inside the rolled score','music',16),
(672,'A red stick lands on the snare','music',17),
(691,'The cut back to the kick meets a second impact','music',17.5),
(729,'The kick fires in the left half of the two-drum view','music',18.5),
(748,'The snare answers on the right','music',19),
(786,'The kick lands again as the three pieces take their places','music',20),
(937,'A downbeat restarts the two-bar guide under the kit','music',32),
(956,'The hi-hat closes and stamps its first small pink note','music',32.5),
(975,'The snare contacts while moving into its score lane','music',33),
(1089,'The playhead begins the second bar on the kick','music',36),
(1108,'The pink hi-hat closes on the first offbeat in bar two','music',36.5),
(1127,'The snare symbol expands under the playhead','music',37),
(1146,'The kick and hat meet under a D minor chord','music',37.5),
(1184,'A short D minor stack pulses over the next kick','music',38.5),
(1203,'The snare and first C chord meet before the score departs','music',39),
(1241,'The pink D5 closes into the vowel of “note”','hold',74),
(1354,'The blue F5 opens over a two-beat span','hold',77),
(1544,'The two sustained loops resolve as tires in the break','music',96),
(1598,'A ratchet tooth catches as the handlebar fitting appears','latch',3),
(1657,'The first horn note opens the high edge of the sky','music',99),
(1669,'The second horn note lifts the waterfront into view','music',99+12/BEAT),
(1678,'The low horn note introduces the road below the front wheel','music',99+21/BEAT),
(1695,'The rider takes the downbeat in the open daylight shot','music',100),
(1752,'A second bridge lamp picks out the next chord','music',101.5),
(1847,'The cut to the crank lands on the next bar','music',104),
(1942,'The portrait takes over from the moving crank','music',106.5),
(1999,'The first portal lights beyond the foreground pier','music',108),
(2055,'Three voice contours pick out the following arch','music',109.5),
(2150,'The rider breaks clear onto the curved red bridge','music',112),
(2302,'The wheels crest the road as the square cover locks into place','music',388),
(2453,'The curved road closes into a red cap on the final production hit','music',392),
(2512,'The real hammer strikes again on the returned bicycle','bell',FIRST),
(2527,'Its rebound sounds the final bell before the mark','bell',SECOND)]
def write(path,values):
    path.write_text(json.dumps(values,indent=2,ensure_ascii=False)+'\n','utf-8')
def sheet():
    assert sorted(set(f for f,*_ in EVENTS))==[f for f,*_ in EVENTS]
    write(D/'cues.json',[dict(frame=f,action=action)for f,action,_,_ in EVENTS])
def ref(f,kind,index):
    if kind=='bell':
        raw=take('bell').mean(axis=1)
        if f<=43:y=stereo(lpf(hpf(raw,150.),9850),.14)
        else:y=stereo(lpf(hpf(raw,40.),9700),-.09)
        return y,index
    if kind=='preview':
        return stereo(sample(104,rate=index),-.05),PREROLL/index
    if kind=='key':
        tone=damp_mode(hpf(sample(index),86),index,LEAD_DB*DAMPING)
        return stereo(tone,{65:-.22,70:.0,74:.24}[index]),pickup(index)
    if kind=='hold':
        x=stretched(index,2.50 if index==74 else 2.)
        return stereo(hpf(x,119),-.14 if index==74 else .22),pickup(index)
    if kind=='music':
        # The stereo recording, independently read before either fader or the bell.
        offset=.012
        start=source_time(index)
        clip=part('this',start-offset,start+.155)
        return clip,offset
    if kind=='latch':
        off,dur,rise,release,pan,hit=5.0679,.106,.032,.048,.12,.044
        y=take('gear2')[stamp_s(off):stamp_s(off+dur)].mean(axis=1)
        return stereo(env(lpf(hpf(y,119),6500.),rise,release),pan),hit
    raise KeyError(kind)
def bell_audit(p,x):
    # Independent corroboration for the early, highly periodic recorded tones.
    # This measures steepness and ringing frequency directly from the AAC. It
    # never upgrades a weak or ambiguous reference match.
    rows=[]
    for f,hz_target in ((28,3256.),(43,3256.),(180,3256*.66),(217,hz(65)),
                         (255,hz(70)),(293,hz(74)),(2512,3256.),(2527,3256.)):
        if not p.lo<=f<p.hi:continue
        pos=round((f-p.lo)*SPF)
        # Compare adjacent 3 ms RMS windows over an 80 ms region.
        radius=stamp_s(.04);d=stamp_s(.003)
        clip=x[pos-radius-d:pos+radius+d].astype('f8')
        power=np.r_[0.,np.cumsum(np.mean(clip**2,axis=1))]
        rms=np.sqrt(np.maximum(0,(power[d:]-power[:-d])/d))
        rise=rms[d:]-rms[:-d]
        at=int(np.argmax(rise))
        y=x[pos+stamp_s(.029):pos+stamp_s(.182)].mean(axis=1)
        n=65536
        spec=np.abs(np.fft.rfft(y*np.hanning(len(y)),n))
        lo=ceil(180*n/SR);hi=round(5000*n/SR)
        peak_i=int(np.argmax(spec[lo:hi]))+lo
        offset=0.
        if peak_i>0:
            a,b,c=np.log(np.maximum(1.e-12,spec[peak_i-1:peak_i+2]))
            if abs(a+c-2*b)>1.e-12:offset=.5*(a-c)/(a+c-2*b)
        observed=(peak_i+offset)*SR/n
        hz_radius=max(8.,hz_target*.009)
        a,b=[round((hz_target+sign*hz_radius)*n/SR)for sign in (-1,1)]
        near=a+int(np.argmax(spec[a:b]))
        p0,p1,p2=np.log(np.maximum(1.e-12,spec[near-1:near+2]))
        local=(near+.5*(p0-p2)/(p0+p2-2*p1))*SR/n
        level=20.*log10(max(1.e-10,float(spec[near]))/max(1.e-10,float(spec[peak_i])))
        rows.append(dict(frame=f,target_hz=round(hz_target,3),strongest_hz=round(float(observed),3),
            peak_near_target_hz=round(local,3),relative_to_strongest_db=round(level,2),
            strongest_rms_rise_ms=round((at-radius)*1000/SR,3),
            rise_db=round(float(db(rms[at+d])-db(rms[at])),2)))
    if rows:
        write(OUT/(p.name+'-check')/'bell-audit.json',rows)
        print('Tones '+json.dumps(rows),flush=True)
    return rows
def chord_audit(p,x):
    # The commercial stereo recording can have overlapping decays. Separately
    # search for the dry notes that were actually struck on these eight keys.
    # This never overwrites or upgrades the independent studio-source matches.
    if p.lo>331 or p.hi<634:return
    output=[]
    radius=.016
    before=round(SR*radius)
    duration=round(.130*SR)
    for k,(b,i) in enumerate(CHORDS):
        t=fr(3,b)
        f=round(t)
        tones=[]
        reference=np.zeros((before+duration,2),'f')
        for n,note in enumerate(VOICINGS[i]):
            # Independent offsets in the source clip, using first-order
            # interpolation rather than the production cubic interpolator.
            rate=hz(note)/RECORDED_MODE
            lead=int(round(PREROLL*SR/rate))
            pos=np.arange(lead+duration)*rate
            a=stamp_s(START)
            r=street()[a:a+int(np.ceil(pos[-1]))+2]
            body=np.interp(pos,np.arange(len(r)),r)
            body[:48]*=np.sin(np.linspace(0,pi/2,48))**2
            y=damp_mode(peak(hpf(body,92),-.7*abs(n-1)),note,DAMPING*STACK_DB)
            reference[before-lead:]+=stereo(y,(-.39,0.,.39)[n])
            tones.append(round(hz(note),3))
        found=stage.find_hit(x,reference,sec(f-p.lo),radius)
        output.append(dict(frame=f,notes_hz=tones,nominal_delay_ms=round((t-f)*1000/FPS,3),**found))
    write(OUT/(p.name+'-check')/'chord-audit.json',output)
    print('Dry chord timing '+str([(v['frame'],v['delay_ms'],v['evidence'])for v in output]),flush=True)
def inspect_hits(p,x):
    sheet()
    bell_audit(p,x)
    chord_audit(p,x)
    result=[];extra=[]
    for f,action,kind,index in EVENTS:
        if not p.lo<=f<p.hi:continue
        y,offset=ref(f,kind,index)
        found=stage.find_hit(x,y,sec(f-p.lo),offset)
        event=dict(frame=f,action=action)
        result.append(dict(**event,**{k:found[k]for k in ('delay_ms','correlation','evidence')}))
        extra.append(dict(**event,**found,reference=kind,parameter=index,hit_s=offset))
    write(OUT/(p.name+'-check')/'matches-full.json',extra)
    if p.name=='final':write(D/'matches.json',result)
    report={k:sum(r['evidence']==k for r in result)for k in ('match','weak','ambiguous')}
    report['max_match_delay_ms']=max([abs(r['delay_ms'])for r in result if r['evidence']=='match']or[0.])
    report['review']=[r['frame']for r in result if r['evidence']!='match' or abs(r['delay_ms'])>1000/FPS]
    print('Timing '+json.dumps(report),flush=True)
    return report
if __name__=='__main__':sheet()

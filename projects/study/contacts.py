"""Acoustic contacts after all effects processing. Run once per edition.

The original direct search stays in match_audio.py. Here the dry acoustic
landmarks, whole trains and a second model-assisted inspection are separate.
"""
from pathlib import Path
import sys
import master
from match_audio import find,detail
import numpy as np
from scipy import ndimage,signal,optimize
from collections import defaultdict,Counter
from argparse import ArgumentParser

RATE=48000
TICK=RATE//60
LOOP=('Enter ','Prompt ','Reply ','Answer ','Ruling ','Half-turn 3 ','Half-turn 4 ',
      'Passing row ','Column ','Axle ','Row ')
DETAIL=('recording','trim','attack','speed','rms_db','pan','passband','taper','reverse','bridge')
STRIKES=('Same','Pieces','Left','One square','I see it','Ink rolls off','Sent')
def title(row):
    name=row['recording']
    if name.startswith('ui/'):return 'ui'
    if name=='bar':return 'pitched'
    if name=='block':return 'wood'
    if name=='chalk':
        if row['attack']==.031:return 'chalk_tap'
        if row['action'].startswith('Row ') or row['action'] in STRIKES:return 'chalk_accent'
    return 'gesture'
def ms(samples):return round(float(samples)/48.,5)
def db(amplitude):return round(float(20.*np.log10(max(1.e-10,float(amplitude)))),3)
def attack(x,p):
    amp=np.max(np.abs(x),axis=1)
    power=np.mean(x.astype('d')**2,axis=1)
    high=float(amp.max())
    marker=dict(peak=int(np.argmax(amp)))
    for n in (12,18):
        marker[f'first_{n}dB']=int(np.flatnonzero(amp>=high*10**(-n/20.))[0])
    for n in (2,8):
        window=ndimage.uniform_filter1d(power,48*n,mode='constant')
        marker[f'power_{n}ms']=int(np.argmax(window))
    return {'level_dBFS':db(high),'relative_samples':{k:v-p for k,v in marker.items()},
            'relative_ms':{k:ms(v-p) for k,v in marker.items()}}
def pitch(x,k):
    # DTFT fine search on the sustained partial. The same timing window
    # follows the note at every pitch and excludes almost all of the attack.
    y=np.mean(x,axis=1).astype('d')
    u=np.arange(len(y))/RATE
    ref=y*np.sqrt(np.maximum(0.,np.hanning(len(y))))
    def mag(hz):
        v=np.exp((-2.j*np.pi*hz)*u)
        return -abs(np.dot(v,ref))
    optimum=optimize.minimize_scalar(mag,bounds=(k*.991,k*1.009),method='bounded').x
    return {'design_Hz':round(float(k),5),'measured_Hz':round(float(optimum),5),
            'cents':round(float(1200.*np.log2(optimum/k)),5)}
def picture():
    # Landmarks are derived from the motion, without looking up any
    # audio commands. Individual typing and repeated events are handled
    # separately below. Gestures have a duration and no unique contact.
    import incipit,conversation,order,mint,squares,recall,crossing,edge,openbook
    import clockwork as k
    F=k.FPS
    contact={}
    def one(name,t,role):contact[name]=(float(t),role)
    distance=516.-(.8*incipit.DOT_X+.6*incipit.DOT_Y)
    when=optimize.brentq(lambda p:incipit.lens(p)[4]-distance,2.24,3.4)
    one('The dot inverts',when,'Dot center crosses the hypotenuse')
    one('Vertical stroke',incipit.UI_CUT,'Caret finishes straightening')
    one('Choose Study',conversation.CHOOSE/F,'Pointer down at Study')
    one('Press',conversation.CHOOSE/F,'Pointer down at Study')
    one('Send question',conversation.SEND/F,'Send button compressed')
    one('Send arrow',conversation.SEND/F,'Send button compressed')
    one('Fit',conversation.GUIDE1[0][0]/F,'First word appears')
    one('How much',conversation.GUIDE2[0][0]/F,'Second line begins')
    one('Left',conversation.GUIDE2[-1][0]/F,'Last word begins')
    one('Tip the sevens',order.DROP,'Grid downbeat')
    one('First pair lands',mint.SPIN_A[1],'First rotation reaches the plane')
    one('Second pair lands',mint.SPIN_B[1],'Second rotation reaches the plane')
    one('Return',recall.ENTER/F,'Reply submitted')
    one('Can you',recall.K1[0][0]/F,'Next turn begins')
    one('One square',recall.K2[0][0]/F,'Key phrase begins')
    one('Instead',recall.K3[0][0]/F,'Sentence closes')
    early,late=1.60,1.78
    for _ in range(36):
        test=(early+late)/2.
        if crossing.punctuation(test)==crossing.PIECES:late=test
        else:early=test
    one('Pieces',k.ASSEMBLY+late,'Plus has become the period in pieces')
    for j,key in enumerate(('Corner locks 3','Corner locks 4','Diagonal fits')):
        start,end=3.,5.
        for _ in range(42):
            test=(start+end)/2.
            if crossing.timing(test)[j]>=1.:end=test
            else:start=test
        one(key,k.ASSEMBLY+end,'Triangle stops moving')
    for j in range(5):
        phase=(j+.5)/5.
        t=optimize.brentq(lambda h:crossing.timing(h)[2]-phase,3.,5.)
        one(f'Passing row {j+1}',k.ASSEMBLY+t,'Leading edge passes row center')
        one(f'Axle {j+1}',k.ASSEMBLY+k.INK_TURN+j*k.INK_LAG+.5*k.INK_LENGTH,
            'Turning strip passes ninety degrees')
    theta=optimize.brentq(
        lambda p:k.INK_START-k.INK_SPAN*crossing.ease(p,k.INK_BEGIN,k.INK_END,k.INK_POWER)-k.INK_FIVE,
        k.INK_BEGIN,k.INK_END)
    one('Change of ink',k.ASSEMBLY+theta,'Ink exchange crosses the center of 5')
    one('Length becomes text',edge.KEYS[-2][0]/F,'5 becomes a typed character')
    one('Period',edge.KEYS[-1][0]/F,'Period appears')
    one('Last return',openbook.SEND,'Student reply leaves the composer')
    for j,t in enumerate(order.RULING):
        one(f'Ruling {j+1}',t,'Center of local gap expansion')
    for k0,n in enumerate((3,4)):
        start,length,lag=squares.FOLD[k0]
        for j in range(2*n-1):
            cells=[]
            for a in range(n):
                b=j-a
                if b<0 or b>=n:continue
                q=optimize.brentq(lambda v:squares.state(v,k0,a,b)-.5,start-.02,start+length+1.)
                cells.append(q)
            one(f'Half-turn {n} row {j+1}',np.mean(cells),'Mean edge-on time of this diagonal of cells')
    marks={'Enter':list(zip(conversation.AT,'@study')),'Prompt':conversation.INPUTS,
           'Reply':recall.K0,'Answer':edge.KEYS}
    typing={}
    for strand,keys in marks.items():
        for f,word in keys:
            label=strand+' '+repr(word.rstrip() or 'space')
            typing.setdefault(label,[]).append((f/F,'Typed characters enter'))
    def action(row):
        name=row['action']
        if name in typing:
            candidates=typing[name]
            return min(candidates,key=lambda v:abs(v[0]-row['attack_sample']/RATE))
        return contact.get(name)
    return action
def plan(score,rows):
    strokes=[]
    for row in rows:
        master.guard.budget(master.BASE)
        x,p=score.sample(**{k:row[k] for k in DETAIL if k in row})
        begin=row['start_sample']
        if begin+p!=row['attack_sample']:raise ValueError((row['action'],begin,p))
        strokes.append((begin,x,p,row))
    return strokes
def lay(strokes,left,right,omit=None):
    out=np.zeros((right-left,2),'f')
    for j,(start,x,_,_) in enumerate(strokes):
        if j==omit or start>=right or start+len(x)<=left:continue
        a=max(start,left)
        b=min(start+len(x),right)
        out[a-left:b-left]+=x[a-start:b-start]
    return out
def common_gain(score,track,strokes,frozen):
    source=track+lay(strokes,0,len(track))
    factor=score.fade(len(source),.052,.197)*score.db(score.STAGE_GAIN)
    peak=np.max(abs(source*factor),axis=1)
    crest=ndimage.maximum_filter1d(peak,size=score.at(.017),mode='nearest')
    gain=np.minimum(1.,.724/(crest+1.e-7))
    factor=factor*ndimage.uniform_filter1d(gain,size=score.at(.009))[:,None]*score.db(score.TRIM)
    error=float(np.max(abs(frozen-source*factor)))
    if error>8./(2**23):raise ValueError(f'PCM does not agree with the sound design ({error}).')
    return factor,error
def groups(raw,strokes):
    # This first path never subtracts the score or any other sounds.
    high=detail(raw,'high')
    takes=[]
    for prefix in LOOP:
        hits=[q for q in strokes if q[3]['action'].startswith(prefix)
              and title(q[3]) in ('ui','chalk_tap','chalk_accent')]
        if len(hits)<2:continue
        a=min(s for s,x,p,row in hits)
        b=max(s+len(x) for s,x,p,row in hits)
        voice=detail(lay(hits,a,b),'high')
        edge=hits[-1][3]['attack_sample']
        b=min(b,edge+round(.083*RATE))
        item=find(high,voice[:b-a],a)
        takes.append({'series':prefix.strip(),'count':len(hits),**item})
    return takes
def residual(i,strokes,media,music,gain):
    # At the fixed gain printed by the compressor, predict each *other*
    # voice. Building this from the other sources avoids re-injecting the
    # target via a copy of the complete soundtrack.
    start,x,p,row=strokes[i]
    length=len(media)
    a=max(0,start)
    b=min(length,start+len(x))
    if b<=a:raise ValueError('Cue outside programme')
    u=max(0,a-2400)
    v=min(length,b+2400)
    bed=(music[u:v]+lay(strokes,u,v,omit=i))*gain[u:v]
    rest=media[u:v]-bed
    ref=x[a-start:b-start]*gain[a:b]
    info=find(rest,ref,a-u)
    power=float(np.mean(ref*ref))
    # A leave-one-out null. If the measured recording contained no
    # target, the signal-to-error ratio would be near or below zero.
    error=float(np.mean((rest[a-u:b-u]-ref)**2))
    info['signal_to_error_dB']=round(10.*np.log10(max(power,1.e-14)/max(error,1.e-14)),3)
    # Keep the full bandwidth result above. A second search listens only
    # within the source EQ already prescribed for this voice in the edit.
    # This limits the influence of AAC differences at higher frequencies.
    filt=signal.butter(2,row['passband'],btype='bandpass',fs=RATE,output='sos')
    band=signal.sosfilt(filt,ref,axis=0)
    room=signal.sosfilt(filt,rest,axis=0)
    voice=find(room,band,a-u)
    voice['passband_Hz']=row['passband']
    info['in_band']=voice
    return info
def turn_contacts(items):
    # The first and last notes follow the last exposed point of a moving
    # letter. Project each path along the tilted sheet and take its exact
    # extremum. Keep the geometric instant and the first complete frame.
    from openbook import (book,ease,final_words,transform,textshape,width,sk,
                          sheet_pose,arrival,FINAL)
    from film import sample_count,EXPOSURE
    from scipy.optimize import brentq
    def transformed(t):
        x,y,z=book(t)
        a=ease(t,40.021,40.748,1.763)
        p,q,r=final_words()
        source=transform(textshape('mode','Book',-.017),
                    x+(54.+width('Study ',63.,'Book',-.017)-.017*63.)*z,y+.367*63.*z,z*63./2048.)
        mode=sk.Path()
        if not source.interpolate(q,1.-a,mode):raise ValueError()
        return mode
    def distance(shape,x,y,h,s):
        frame=sk.Matrix.MakeAll(1.,-s/h,s*y/h-x,0.,1.,0.,0.,0.,1.)
        temp=sk.Path()
        shape.transform(frame,temp)
        return float(temp.computeTightBounds().right())
    def mark(t,k):
        x,y,h,u,v,H,d,lean=sheet_pose(t)
        if k==0:return distance(transformed(t),u,v,H,lean)
        if k==1:return -(x-lean*y/h)
        r=final_words()[2]
        shift=69.*(1.-arrival(t,40.769,FINAL,2.527))
        return distance(r,x,y-shift,h,lean)
    def check():
        times={q['action']:q for q in items}
        events={}
        for k,(action,begin,end,why) in enumerate((
            ('Book',40.483,40.629,'The white ink in the interpolated word mode clears the lifted edge.'),
            ('Page',40.751,40.889,'The first white corner of paper is visible at upper left.'),
            ('ChatGPT',41.204,41.315,'The entire moving title in ChatGPT clears the trailing blue edge.'))):
            t=brentq(lambda p:mark(p,k),begin,end)
            row=times[action]
            peak=(row['attack_sample']+row['dry']['relative_samples']['peak'])/48000.
            entry={'event':why,'visual_time_s':float(t),'visual_frame':t*60.,
                'audio_peak_s':peak,'peak_offset_ms':(peak-t)*1000.}
            for frame in range(int(t*60.),int(t*60.)+4):
                n=sample_count(frame/60.)
                if (frame-(.5-.5/n)*EXPOSURE)/60.>=t:break
            else:raise ValueError('No fully open frame.')
            entry['first_whole_frame']=frame
            entry['shutter_samples']=n
            entry['peak_from_whole_frame_ms']=(peak-frame/60.)*1000.
            events[action]=entry
        return events
    return check()
def range_report(items):
    def pair(values):return [round(float(min(values)),4),round(float(max(values)),4)] if values else None
    extents={}
    for key in sorted({i['family'] for i in items}):
        rows=[i for i in items if i['family']==key]
        extents[key]={'n':len(rows)}
        for field in ('first_18dB','peak','power_2ms'):
            extents[key][field+'_ms']=pair([v['dry']['relative_ms'][field] for v in rows])
        cues=[r for r in rows if 'picture' in r]
        extents[key]['visual_contacts']=len(cues)
        extents[key]['picture_to_peak_ms']=pair([v['picture']['peak_delta_ms'] for v in cues])
        extents[key]['model_alignment_ms']=pair([v['residual']['delay_ms'] for v in rows])
        extents[key]['minimum_residual_correlation']=round(float(min(v['residual']['correlation'] for v in rows)),5)
        extents[key]['band_alignment_ms']=pair([v['residual']['in_band']['delay_ms'] for v in rows])
        extents[key]['minimum_band_correlation']=round(float(min(v['residual']['in_band']['correlation'] for v in rows)),5)
    return extents
def run(edition,movie=None,out=None):
    book=master.destination(edition)
    path=movie or book.with_suffix('.mp4')
    receipt=master.load(book/'receipt.json')
    frozen=book/'sealed'
    if master.hash_file(path)!=receipt['master_sha256']:raise ValueError('Wrong movie.')
    if master.project_record(frozen)!=master.load(book/'plan.json')['hashes']:raise ValueError('Design changed.')
    master.external(master.load(frozen/'sources.json'),True)
    sys.path.insert(0,str(frozen))
    import tones as score
    if Path(score.__file__).resolve().parent!=frozen.resolve():raise ValueError('Use a clean Python process for each edition.')
    cues=book/'sound/cues.json'
    pcm=book/'sound/score.wav'
    if master.hash_file(cues)!=receipt['audio']['cues_sha256']:raise ValueError('Cue sheet changed.')
    if master.hash_file(pcm)!=receipt['audio']['sha256']:raise ValueError('Score changed.')
    n=score.at(score.DURATION)
    raw=score.decode(path)[:n]
    if len(raw)!=n:raise ValueError('AAC ends before the picture.')
    original=score.decode(pcm)
    music=score.Desk().music('cipher')
    strokes=plan(score,master.load(cues))
    gain,error=common_gain(score,music,strokes,original)
    click_series=groups(raw,strokes)
    anchor=picture()
    notes={}
    items=[]
    for i,(start,x,p,row) in enumerate(strokes):
        master.guard.budget(master.BASE)
        dry=attack(x,p)
        part={'index':i,'action':row['action'],'family':title(row),'recording':row['recording'],
            'frame':row['frame'],'attack_sample':row['attack_sample'],'dry':dry,
            'residual':residual(i,strokes,raw,music,gain)}
        arc=anchor(row)
        if arc is not None:
            t,role=arc
            first=row['attack_sample']+dry['relative_samples']['first_18dB']
            peak=row['attack_sample']+dry['relative_samples']['peak']
            part['picture']={'time_s':round(t,8),'frame':round(60.*t,5),'event':role,
                             'first_delta_ms':ms(first-t*RATE),'peak_delta_ms':ms(peak-t*RATE)}
        if row['recording']=='bar':
            index=round(row['speed']*score.HIT/score.ROOT)
            key='soft' if row['action']=='Low fifth' else str(index)
            if key not in notes:notes[key]=pitch(x,index*score.ROOT)
            part['bar']=key
        items.append(part)
    summary=range_report(items)
    rules=dict(
        dry='Each trimmed recording after rate change, filters, channel balance, envelope and any phase edit, before music and limiting. Times in samples and ms relative to its marker.',
        peak='Maximum absolute sample in either channel. First is the first sample within 12 or 18 dB of that peak. Power times are centers of maximum-energy windows.',
        gesture='A movement cue has a duration. Its intended marker need not be the loudest point of the recording.',
        picture='The subset of contacts with a unique visual reference. Times come from the drawing and animation functions. First and peak are measured against that independent visual time.',
        group='Unsubtracted AAC mix searched against a whole train of isolated shaped UI or chalk sounds. Same weighting and ±50 ms search as match_audio.',
        residual='Supporting model-assisted search. Recreate all other voices at the common printed gain, subtract them from decoded AAC and search the remaining waveform against this one voice within ±50 ms. Unweighted. This is separate from direct measurement.',
        in_band='The same model-assisted search after applying the individual cue’s production EQ a second time to both channels of the reference and the residual.',
        error='Rebuilt sum compared to 24-bit pre-encoder PCM. Floating point accumulation order and PCM truncation account for sub-LSB and near-LSB differences.')
    report={'sha256':receipt['master_sha256'],'sample_rate':RATE,'rules':rules,'pcm_max_error':error,
            'counts':dict(Counter(v['family'] for v in items)),'bar':notes,'summary':summary,
            'page_events':turn_contacts(items),'unsubtracted_groups':click_series,'contacts':items}
    output=out or master.SCRATCH/(edition+'-proof')/'audio'
    output.mkdir(exist_ok=True,parents=True)
    master.save(output/'contacts.json',report)
    for k,v in summary.items():print(k,v)
    for r in click_series:print(r['series'],r['count'],r['delay_samples'],r['correlation'],r['evidence'])
    print('picture',sum('picture' in v for v in items),'PCM error',error)
    print('model',Counter(r['residual']['delay_samples'] for r in items))
    print('model in band',Counter(r['residual']['in_band']['delay_samples'] for r in items))
    return report
if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('edition')
    a.add_argument('--movie',type=Path)
    a.add_argument('--out',type=Path)
    p=a.parse_args()
    run(p.edition,p.movie,p.out)

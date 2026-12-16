"""Compare the two key contacts and their secondary beats after AAC encoding.

Check the decoded track against the complete synchronized stereo mix and a
band-limited mono sum. The sound-effect and music envelopes in the chart come
from the actual production stems before encoding. The source-specific delay
measurements live in audit_mix.py separately.
"""
from score import *
from contact import state

CUES=[
    (375,'Selection'),(397,'First digit'),(408,'Second digit'),(763,'Gutter'),
    (900,'Menu highlight'),(1006,'First Tab'),(1093,'First green'),(1195,'First iris'),
    (1394,'Proposal'),(1548,'Second Tab'),(1599,'Rib'),(1650,'Count'),(1700,'Seat'),
    (2223,'First reverse'),(2312,'Last reverse'),(2355,'Seam contact'),(2477,'Last beat')]
PASS=(235.,7250.)

def level(x):
    return float(10.*np.log10(max(1.e-16,float(np.mean(x*x)))))

def band(x):
    sos=signal.butter(3,PASS,btype='bandpass',fs=SR,output='sos')
    return signal.sosfilt(sos,x,axis=0).astype('f4')

def delay(a,b,start,stop,margin=96):
    # A transport check of a known complete mixed waveform, measured locally.
    # Preserve the sample offset and a nearby competitor separately.
    template=a[start:stop].astype('f8')
    available=b[start-margin:stop+margin].astype('f8')
    signal_power=np.sum(template**2)
    sliding=np.r_[0.,np.cumsum(available**2)]
    duration=stop-start
    denom=np.sqrt(signal_power*(sliding[duration:]-sliding[:-duration]))
    score=signal.correlate(available,template,'valid',method='fft')/np.maximum(denom,1.e-16)
    pick=int(np.argmax(score))
    rival=score[np.abs(np.arange(len(score))-pick)>=12].max()
    return dict(sample=pick-margin,rho=round(float(score[pick]),6),runner=round(float(rival),6))

def curve(x,length,xlow=-53.,xhigh=-8.):
    # 1.67 ms RMS bins connect the audio to subframe keyboard motion.
    y=x.reshape(length,80)
    power=10.*np.log10(np.maximum(np.mean(y*y,axis=1),1.e-10))
    return np.clip((power-xlow)/(xhigh-xlow),.0,1.)

def panel(folder,bed,touch,total,release):
    canvas=Image.new('RGB',(1024,776),(10,15,22))
    pen=ImageDraw.Draw(canvas)
    title=(228,238,244);body=(152,178,204)
    headings=[('Key travel',(201,164,255)),('Score',(107,139,172)),('Contact layers',(174,252,95)),('Released mono',(245,247,241))]
    for j,(name,color) in enumerate(headings):
        x=151+j*200
        pen.line((x,21,x+26,21),color,width=3)
        pen.text((x+33,14),name,color)
    for i,(ref,label) in enumerate(((1006,'First Tab'),(1548,'Second Tab'))):
        first=ref-13
        span=30
        left=66
        width=900
        height=268
        top=78+i*357
        def x(f):return int(round(left+(f-first)*width/span))
        def y(v):return int(round(top+height*(1.-v)))
        pen.text((left,top-29),label+'    '+str(ref),title)
        for k in range(first,first+span+1):
            value=(76,109,134) if k==ref else (54,69,87) if k%5==0 else (24,35,48)
            pen.line((x(k),top,x(k),top+height),value,width=1)
            if k%5==0:pen.text((x(k)-11,top+height+6),str(k),body)
        for n in (-53,-44,-35,-26,-17,-8):
            row=y((n+53)/45.)
            pen.line((left,row,left+width,row),(29,39,50),width=1)
            pen.text((left-32,row-6),str(n),body)
        bins=10*span
        positions=first+(np.arange(bins)+.5)/10.
        section=slice(first*TICK,(first+span)*TICK)
        forces=np.interp(positions,np.arange(first,first+span+1),[state(k).force for k in range(first,first+span+1)])
        lines=[forces,*[curve(v[section],bins) for v in (bed,touch,release)]]
        for j,(vals,(_,color)) in enumerate(zip(lines,headings)):
            pts=[(x(n),y(v)) for n,v in zip(positions,vals)]
            pen.line(pts,color,width=2 if j in (0,3) else 1)
        pen.line((x(ref),top-6,x(ref),top+height),(223,209,111),width=1)
        pen.text((x(ref)+5,top-23),'full travel',(230,208,109))
        pen.text((x(ref+1)+7,top+12),'response',(188,205,222))
    pen.text((66,752),'Frame at 60 Hz     Mono RMS, 235 to 7250 Hz     80 samples per bin     Key travel normalized',body)
    canvas.save(folder/'phone-contact.png',compress_level=2)

def test(folder,expected,track,stems=None):
    if expected.shape!=track.shape:raise ValueError((expected.shape,track.shape))
    decoded=band(track)
    before=band(expected.mean(1))
    after=decoded.mean(1)
    rows=[]
    for k,label in CUES:
        p=k*TICK
        short=slice(p-672,p+672)
        v=decoded[short]
        stereo=level(v);mono=level(after[short])
        residual=level(before[short]-after[short])
        phase=np.corrcoef(v[:,0],v[:,1])[0,1]
        local=delay(before,after,p-2208,p+2208)
        row=dict(frame=k,label=label,stereo_rms_db=round(stereo,3),mono_rms_db=round(mono,3),
            fold_db=round(mono-stereo,3),lr=round(float(phase),5),error_db=round(residual,3),
            relative_error_db=round(residual-mono,3),transport=local)
        rows.append(row)
    record=dict(filter_hz=PASS,reference_frames='Zero based. At 48 kHz each frame is 800 samples.',
        comparison='28 ms band-limited RMS. Local delay uses 92 ms of the complete mono bus and a two millisecond search each side.',
        transport='sample is the peak delay in audio samples for the complete mix. It does not isolate a particular recording.',
        frame_count=len(after)//TICK,stereo_rms_db=round(level(decoded),4),mono_rms_db=round(level(after),4),
        release_error_db=round(level(after-before),4),last_sample_db=dbfs(track[-1]),events=rows)
    if stems is not None:
        mix,gain=stems
        song=band(mix.song.mean(1)*gain)
        touch=band(mix.sfx.mean(1)*gain)
        for row in rows:
            p=row['frame']*TICK
            section=slice(p-672,p+672)
            row['contact_relative_to_score_db']=round(level(touch[section])-level(song[section]),3)
        panel(folder,song,touch,before,after)
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'phone-contact.json').write_text(json.dumps(record,indent=2),'utf8')
    print('Local lag of complete mix',sorted(set(v['transport']['sample'] for v in rows)),'samples',flush=True)
    return record

if __name__=='__main__':
    from audit_mix import decoded
    stem=ROOT/'research/precision'
    previous,rate=sf.read(ROOT/'monitor.wav',dtype='float32')
    assert rate==SR
    pcm=decoded(ROOT/'draft-a.mp4',len(previous))
    data=test(stem,previous,pcm)
    for q in data['events']:
        print(q['frame'],q['label'],q['fold_db'],q['relative_error_db'],q['transport'])

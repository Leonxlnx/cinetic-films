"""Calibrate the two recorded mouse contacts against their actual travel.
The strongest raw pressure sample is measured before any pitch change.
For each chosen rate, also check the effect of the delivery filters.
"""
import reels as r
from reels import D
import matches,music
import numpy as np
import soundfile as sf
from score import FS,Score,add,samples,db

def travel(observed):
    """Read the actual arrow compression in the four animated views.
    Strip the camera scale away before locating the moment of contact.
    """
    import interface as ui,gemini as g,sheet as grid
    from timing import PRESS,EXPORT,OPEN,CHOOSE,TRANSIT
    from typecase import sheet
    page,c=sheet(1920.,1080.,.0625);c.translate(960.,540.)
    values=[]
    def cursor(context,x,y,scale=1.,angle=-4.,o=1.):
        if o>.25:values.append(scale)
    def none(*args,**kwargs):pass
    original=[]
    for module in (g,grid,ui):
        for name,val in [('pointer',cursor),('icon',none),('disk',none),('rr',none),('blit',none),('label',none)]:
            if hasattr(module,name):
                original.append((module,name,getattr(module,name)));setattr(module,name,val)
    report=[]
    def question(t):return ui.prompt_cam()(t)[2]
    def answer(t):return ui.answer_cam()(min(TRANSIT,t))[2]
    try:
        for i,(time,scene,camera) in enumerate(((PRESS,ui.query,question),(EXPORT,ui.response,answer),
                                              (OPEN,ui.response,answer),(CHOOSE,grid.setup,lambda _:1.))):
            a,b=observed[2*i:2*i+2]
            # One millisecond spacing, with the click and release included exactly.
            offsets=sorted(set([*.001*np.arange(-83,85),.0,(b['frame']-a['frame'])/60.]))
            widths=[]
            for dt in offsets:
                values.clear();t=float(time+dt)
                c.save();scene(c,t);c.restore()
                if len(values)!=1:raise RuntimeError('Expected exactly one pointer.')
                widths.append(float(values[0]/camera(t)))
            m=min(widths);center=offsets[widths.index(m)]
            maximum=max(widths);release=widths[offsets.index((b['frame']-a['frame'])/60.)]
            record=dict(frame=a['frame'],frame_at_minimum_scale=round(float((time+center)*60),4),
                        compression_percent=round(100.*(1.-m/maximum),3),
                        remaining_at_release_percent=round(100.*(1.-release/maximum),3),
                        sound_lag_ms=round(a['after_ms']-float(center)*1000.,4))
            report.append(record);print('Pointer',record,flush=True)
    finally:
        for module,name,val in original:setattr(module,name,val)
    return report
def check():
    track=Score()
    contacts=track.take
    def only(name,*args,**kwargs):
        if name.startswith('mouse'):contacts(name,*args,**kwargs)
    track.take=only
    for func in (music.request,music.receipt,music.threaded,music.select_row):func(track)
    assert len(track.cues)==8
    raw={}
    for file,target in (('mouseclick1.ogg',music.PRESS_SOUND),('mouserelease1.ogg',music.RELEASE_SOUND)):
        x,hz=sf.read(D/'audio'/file,always_2d=True)
        peak=int(np.argmax(np.abs(x.mean(axis=1))))
        if abs(peak/hz-target)>1.e-6:raise ValueError(f'Check original contact at {peak}/{hz}.')
        raw[file]=dict(rate=hz,peak=peak,ms=round(peak*1000./hz,4))
    old={q['action']:q for q in r.read(D/'prev/lineup-B-cues.json')}
    group=[];observed=[]
    for i,cue in enumerate(track.cues):
        prior=old[cue['action']]
        if any(cue[k]!=prior[k] for k in cue if k!='source_sync_s'):raise ValueError('Another control changed.')
        x,n=matches.reference(cue);_,previous=matches.reference(prior)
        k=int(np.abs(x).max(axis=1).argmax());ms=1000./FS
        received=round((k-n)*ms,4)
        if abs(received)>1.:raise ValueError('Pressure falls more than 1 ms away.')
        observed.append(dict(frame=cue['frame'],action=cue['action'],before_ms=round((k-previous)*ms,4),
               after_ms=received,filtered_peak=k,sync_offset=n))
        if i%2==0:
            anchor=cue['frame']
            copies=[np.zeros((samples(.495),2),'f4') for _ in range(2)]
        # First the previous pressure timing, then the corrected one.
        for clip,offset in zip(copies,(previous,n)):
            add(clip,x,(cue['frame']-anchor)*r.SAMPLES+samples(.095)-offset,float(db(cue['gain_db'])))
        if i%2:group.extend(copies)
    output=np.concatenate(group)
    sf.write(D/'cache/presses-ab.wav',output*.72/max(.1,float(np.abs(output).max())),FS)
    r.dump(D/'cache/pressure.json',dict(raw=raw,edited=observed,pointer=travel(observed)))
    return observed
if __name__=='__main__':
    for c in check():print(c['frame'],c['before_ms'],c['after_ms'])


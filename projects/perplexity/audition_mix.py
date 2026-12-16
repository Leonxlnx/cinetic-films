"""Short monitors, a level-matched A/B and a contact-only sound check."""
from machine import *
from soundtrack import *
def montage(x,spans,path,stereo=False,rate=24000):
    clips=[]
    for a,b in spans:
        shot=x[max(0,samples(a)):min(len(x),samples(b))].copy()
        n=samples(.022)
        shot[:n]*=arrange.soft(n)[:,None]
        shot[-n:]*=arrange.soft(n)[::-1,None]
        clips.append(shot)
        clips.append(np.zeros((samples(.11),2),'f'))
    audio=np.concatenate(clips,axis=0)
    if not stereo:audio=audio.mean(1)
    if SR!=rate:audio=signal.resample_poly(audio,rate,SR,axis=0)
    sf.write(P/'ref'/(path+'.wav'),audio,rate)
def check():
    require_gate()
    medley=[(0.,3.09),(7.7,8.52),(10.69,12.13),(17.91,19.5),(22.10,23.99),(29.46,30.51),(39.55,43.26)]
    for variant in sys.argv[1:] or ['dew','close','far']:
        print(heartbeat(),variant,flush=True)
        score,wet=tracks(variant)
        finished,stats=master(score+wet)
        print(stats,flush=True)
        montage(finished,medley,'listen-'+variant)
        hits=anchors(variant)
        Path('ref/listen-'+variant+'.json').write_text(json.dumps(dict(profile=variant,stats=stats,sources=hits),indent=2),encoding='utf-8')
        if variant=='dew':
            for row in hits:print(row['frame'],row.get('contact'))
            montage(wet,[(g.frame/60-.21,g.frame/60+.38) for g in layers(variant)],'contacts-'+variant,stereo=True)
            montage(finished,[(3.7,4.84),(12.48,13.89),(21.64,24.5),(34.04,34.94),(40.04,45.)],'stereo-'+variant,stereo=True)
        print(heartbeat(),variant,'done',flush=True)
if __name__=="__main__":check()

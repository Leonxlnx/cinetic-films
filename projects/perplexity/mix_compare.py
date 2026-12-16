"""Check how much of each recorded gesture survives in its musical context."""
from machine import *
from soundtrack import *
from audition_mix import montage
def energy(x):
    z=x.mean(1)
    w=signal.windows.hann(len(z))
    s=np.abs(np.fft.rfft(w*z,n=4096))**2
    f=np.fft.rfftfreq(4096,1./SR)
    limits=[110.,350.,1060.,2300.,5100.,10100.,16000.]
    return np.array([s[(f>=a)&(f<b)].mean() for a,b in zip(limits,limits[1:])])
def monitor(variant):
    check=local_stage()
    music,foley=tracks(variant)
    finished,metrics=master(music+foley)
    print(heartbeat(),variant,metrics)
    checks=[]
    for g in layers(variant):
        y,mark=build_take(g)
        cut=slice(g.mark-samples(.019),g.mark+samples(.034))
        a=energy(foley[cut])
        b=energy(music[cut])
        snr=10.*np.log10((a+1.e-10)/(b+1.e-10))
        present=10.*np.log10((a+1.e-10)/(a.max()+1.e-10))>-28.
        hit=check.find_hit(finished,y,g.frame/60,mark/SR) if check else {}
        print('%4d '%g.frame,' '.join('%4.1f'%n if ok else '   -' for n,ok in zip(snr,present)),hit.get('delay_ms'),hit.get('correlation'),hit.get('evidence'))
        checks.append(dict(frame=g.frame,relative_db=snr.tolist(),music=b.tolist(),foley=a.tolist(),hit=hit))
    Path('ref/dynamics-'+variant+'.json').write_text(json.dumps(dict(metrics=metrics,checks=checks),indent=2),encoding='utf-8')
    montage(finished,[(.19,1.22),(2.47,3.54),(7.81,8.52),(10.69,12.13),(17.91,19.5),(22.10,23.99),(29.46,30.51),(39.55,43.26)],'mix-'+variant)
    montage(finished,[(20.07,24.83),(29.39,30.87),(33.96,34.96),(39.82,42.23)],'pair-'+variant,stereo=True)
if __name__=="__main__":
    require_gate()
    for name in sys.argv[1:] or ['dew','facet']:monitor(name)

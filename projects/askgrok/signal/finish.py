"""Master the film at 48 kHz. Sound pressure is checked again after AAC."""
from studio import A,D,P,Q,guard,ROOT
import sys
sys.path[:0]=[str(P),str(Q)]
from tail import *
from groove import ride
import delivery_mix as mastering
import stage
import hashlib,collections,time
from pathlib import Path
from scipy import ndimage as ndi

def sha(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()
def save(p,x):
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
class Track(Recorder):
    def __init__(self,length=N,change=None):
        super().__init__(length)
        self.takes=[]
        self.change=change or {}
    def hit(self,f,action,sound,peak,pan=0):
        peak+=self.change.get(f,.0)
        if sound.attack<0:
            sound=Sound.of(np.pad(sound.y,((-sound.attack,0),(0,0))))
        elif sound.attack>=len(sound):
            sound=Sound.of(np.pad(sound.y,((0,sound.attack-len(sound)+4),(0,0))),sound.attack)
        self.takes.append((f,action,sound.pan(pan).to(peak)))
        return super().hit(f,action,sound,peak,pan)
    def score(self):
        for fn in (initial,native,pathway,picture,fourth,tail):
            fn(self)
        self.contacts.sort(key=lambda c:c['frame'])
        self.takes.sort(key=lambda c:c[0])
        assert all(type(f) is int and f<2700 and 0<=z.attack<len(z) for f,a,z in self.takes)
        return self

def weights(cut='a'):
    v={2363:.82,2371:.79,2024:1.04,2036:-1.6,1790:-.4,1949:-2.,2263:-.7,452:-1.5,454:-1.5,
            11:-.71,31:-.29,413:.65,428:-.33,582:.64,1200:.83,1262:.79,1296:.59,1216:-1.,
            2144:.71,2159:.98,2174:-.14,2177:-.91,2180:.53}
    if cut!='a':
        v.update({11:-1.3,55:-.76,67:-.31,110:-.5,151:.43,200:-.72,203:-1.07,340:-1.42,341:.33,
                  428:-1.421,449:.733,463:.51,474:-1.71,529:.73,532:.51,542:.23,557:-.32,572:-1.03,
                  587:.46,591:1.04,619:.35,660:-1.01,690:-.64,699:.492,727:-1.441,731:-1.3,835:-.376,
                  893:1.16,901:-.34,916:.51,951:-.39,1017:.531,1033:-.39,1044:.511,1057:.294,
                  1127:-.613,1141:-1.249,1151:2.60,1181:.249,1351:1.13,1379:-.911,1392:-.641,
                  1595:-1.31,1636:-1.,1706:.54,1724:.63,1733:1.836,1739:-1.732,1751:-1.23,
                  1790:-.73,1871:-1.11,1908:.12,1923:-.91,1971:-.542,2016:-1.317,2024:1.46,
                  2046:.715,2099:-.815,2115:.67,2128:.82,2144:.838,2159:.52,2184:.91,2194:1.23,
                  2263:-.775,2275:.83,2285:.432,2307:-.565,2316:1.3,2322:.78,2327:.955,2333:1.172,
                  2349:.48,2371:1.05,2449:-.689,2535:-.613,2560:-.432,2588:1.11})
    if cut in ('c','d'):
        v.update({0:-1.73,6:-1.28,21:-1.2,26:.88,31:-.784,54:-2.324,60:.134,67:1.108,100:-.35,109:.138,
            116:-1.03,126:-1.4,132:.676,143:-1.35,151:.32,189:-1.78,195:-1.13,226:-.945,241:.23,
            288:1.22,322:-.79,360:-2.725,378:1.079,406:-2.9,437:-1.973,454:-1.03,493:1.39,496:.82,
            505:-.731,511:-.83,529:1.6,532:1.84,542:1.141,557:.19,572:-1.35,587:1.22,591:1.24,608:-1.45,
            619:.86,643:.33,703:-.76,731:-1.562,751:-.33,799:-.429,814:.12,835:-.564,851:-.38,
            901:.35,1017:.41,1033:-.944,1075:.23,1127:-.192,1151:2.9,1181:-.61,1322:.28,1338:-1.322,
            1446:-.732,1487:-1.75,1504:-1.54,1595:-1.736,1636:-1.499,1706:.012,1716:-.623,1733:1.097,
            1780:-.441,1829:.615,1908:-.981,1923:-.37,2003:-.571,2036:-.901,2046:.16,
            2144:.44,2159:.52,2180:.88,2194:.94,2275:-1.123,2316:1.21,2322:.941,2327:.955,2333:1.172,
            2349:.51,2371:.71,2449:-.231,2463:.23,2535:-.237,2560:-1.394,2588:1.96})
    return v
def third(y,cut):
    from groove import filter0
    # Loosen the syncopation. Warm the title, then let the groove open as the native app arrives.
    # Hard pans are reserved for the two different jobs.
    src=y.copy()
    for lo,hi,c1,c2,knee,lift,rest in [
        (0,160,29,92,676.,.601,-.12),
        (297,453,348,405,1021.,.51,.072),
        (469,563,482,518,602.,.32,-.041),
        (604,769,664,704,1171.,.58,.032),
        (772,901,789,852,1762.,.327,-.035),
        (1127,1365,1193,1312,483.,.24,.018),
        (1432,1566,1478,1521,1346.,.411,-.02),
        (2129,2250,2134,2182,947.,.137,.13),
        (2392,2533,2419,2443,871.,.306,.024)]:
        sl=slice(lo*T,hi*T)
        t=np.arange(lo*T,hi*T)/T
        w=(ease(t,lo,c1)*ease(t,hi,c2))[:,None]
        body=filter0(src[sl],knee)
        rhythm=src[sl]-filter0(src[sl],7610.)
        x=body+.97*rhythm
        new=src[sl]*(1.-lift*w)+x*w*lift+body*w*rest
        y[sl]=new
    # Detailed movement on cymbals and paper. Keep the low voice monophonic.
    mid=filter0(y,1050.)
    brighter=filter0(y,7400.)-mid
    y+=.147*(brighter-brighter.mean(axis=1,keepdims=True))
    t=np.arange(N)/T
    # Capture the opening outline. Let the same intervals hang in the room very quietly at the end.
    crystal=layers(ring(76.,.77,.187,.21,.019,.016,23).to(-1.),
                  ring(83.,.886,.142,.28,.008,.0,41).offset(.122).pan(.13).to(-1.46),
                  ring(88.,.718,.108,.174,.022,.03,18).offset(.27).pan(-.181).to(-4.77))
    chord=chamber(crystal,-10.51,.961,.164,seed=116)
    chord.to(-23.76).place(y,60*T)
    # Air rising under the two groups. A drop into the one empty cell of the sequence.
    strings=pad(71,52,3.349,.472,.404)
    strings.to(-23.413).place(y,308*T)
    rise=band(src[466*T:512*T],862.,3888.)
    flip=Sound.of(rise).mirror().taper(.446,.09)
    put(y,flip.to(-26.74).y,408*T)
    # Leave space for the actual printed button and cut the reedy top at the release.
    for f,level in [(409,1.56),(448,.445),(583,.682),(913,.467),(1734,.933),(2371,.567),(2563,.35)]:
        mastering.notch(y,f,level,.163,.188)
    return y
def second(y,cut):
    # A shift of focus. Keep the low anchor while the melody briefly leaves the
    # foreground for the greeting, the lacquer blades and the clock. Maintain air.
    from groove import filter0
    for start,stop,t1,t2,knee,deep,top in [
             (29,99,51,78,930.,.51,.887),
             (324,447,355,414,1678.,.61,.956),
             (539,716,572,648,1215.,.226,.832),
             (861,930,879,899,3081.,.452,.944),
             (962,1118,992,1037,851.,.571,.876),
             (1130,1369,1183,1316,268.,.926,.451),
             (1472,1703,1574,1651,683.,.65,.716),
             (1692,1800,1723,1761,1331.,.766,.317),
             (2076,2258,2124,2203,553.,.785,.574),
             (2270,2434,2308,2377,716.,.439,.768),
             (2470,2609,2512,2583,1345.,.41,.664)]:
        lo,hi=start*T,stop*T
        sig=y[lo:hi].copy()
        t=np.arange(lo,hi)/T
        curve=(ease(t,start,t1)*ease(t,stop,t2))[:,None]
        bottom=filter0(sig,knee,2)
        ceiling=filter0(sig,6840.,2)
        mid=ceiling-bottom
        focus=sig-mid*deep-(sig-ceiling)*(1.-top)
        y[lo:hi]=sig*(1.-curve)+focus*curve
    # A stereo send made from the preceding pluck. Keep the opening and closing clean.
    copy=y.copy()
    for pos,b,duration,ms,db in [(1087,1169,132,110,-12.2),(1910,1944,64,100,-17.1),(2204,2232,48,90,-19.)]:
        sample=copy[pos*T:(pos+duration//2)*T].copy()
        amount=2*len(sample)
        m=signal.resample_poly(sample[:,::-1],2,1,axis=0)
        m=band(m,523.,4636.)
        m*=trim_env(amount,ms*48,round(.16*R))[:,None]
        put(y,m*gain(db),b*T)
    high=filter0(y,5130.,2)
    mid=filter0(y,1915.,2)
    y-=(high-mid)*.116
    return y
def bedmix(cut):
    # Separate gestures for the copy, the artwork, and the taps while the user is in control.
    y=read(D/'bed-foil.wav')
    y+=.222*read(D/'bed-kit.wav')
    assert y.shape==(N,2)
    for f,amount,pre,post in [
          (0,1.35,.09,.248),(30,.77,.128,.16),(65,.72,.167,.134),
          (109,.92,.162,.187),(191,.85,.19,.141),(228,1.36,.22,.141),
          (268,1.02,.16,.138),(341,1.25,.214,.381),(380,.64,.226,.139),
          (413,1.89,.187,.219),(449,2.01,.18,.27),(485,1.36,.321,.355),
          (581,1.03,.22,.44),(655,.75,.22,.22),(700,1.71,.211,.228),
          (742,.53,.27,.25),(812,1.03,.178,.239),(899,2.06,.241,.296),
          (1029,1.73,.27,.35),(1154,.76,.14,.153),(1181,1.6,.107,.18),
          (1204,1.2,.18,.166),(1277,1.11,.429,.612),(1353,1.33,.24,.341),
          (1393,.61,.215,.149),(1495,1.2,.266,.306),(1579,1.68,.22,.228),
          (1618,.92,.18,.43),(1668,2.65,.21,.23),(1719,1.04,.21,.27),
          (1741,.81,.213,.197),(1817,.46,.17,.22),(1863,.68,.19,.188),
          (1908,1.75,.181,.22),(2024,1.97,.153,.127),(2046,1.3,.24,.221),
          (2098,1.22,.261,.237),(2164,2.,.721,.46),(2220,1.131,.24,.42),
          (2250,1.614,.21,.28),(2285,1.886,.436,.33),(2320,1.41,.2,.26),
          (2357,.661,.19,.47),(2419,1.61,.3,.23),(2532,1.58,.263,.322),
          (2561,1.017,.157,.18),(2587,2.26,.215,.39)]:
        mastering.notch(y,f,amount,pre,post)
    if cut!='a':y=second(y,cut)
    if cut in ('c','d'):y=third(y,cut)
    y*=trim_env(N,62,4671)[:,None]
    return y
def fxmix(t,cut):
    y=t.mix.copy()
    # Protect the very highest octaves of close mic paper and key attacks at phone distance.
    bright=band(y,6500.,None)
    y-=bright*.114
    y*=trim_env(N,66,9338)[:,None]
    return y
def signal_check(clip,program,span=0.07):
    out=[]
    for f,label,z in clip.takes:
        flags=stage.find_hit(program,z.y,f/60,z.attack/R,span)
        out.append(dict(frame=f,action=label,**flags))
    return out
def compare_full(mix,after,points):
    checks=[]
    for c in points:
        f=c['frame']
        lo=max(0,f*T-int(.066*R))
        x=mix[lo:min(N,lo+12480)]
        results=stage.find_hit(after,x,f/60,(f*T-lo)/R)
        checks.append(dict(frame=f,action=c['action'],**results))
    return checks
def report(label,results):
    hist=collections.Counter(c['evidence'] for c in results)
    lag=max([abs(c['delay_ms']) for c in results if c['evidence']=='match']+[0.])
    print(label,hist,'max match',lag,flush=True)
    return dict(counts=hist,largest_delay_ms=lag)
def monitor(cut='a',check='brief'):
    assert cut.isalnum()
    start=time.perf_counter()
    folder=D/('mix-'+cut)
    label=cut
    if cut in ('e','f','g'):cut='d'
    folder.mkdir(exist_ok=True)
    guard.budget(P,10)
    r=Track(change=weights(cut)).score()
    y=bedmix(cut)
    x=fxmix(r,cut)
    for key,s in [('music',y),('effects',x),('mix',x+y)]:
        print(key,round(mastering.loudness(s),2),round(np.max(abs(s)),3),s.shape)
    p,hist=mastering.shave(x+y,-14.48,-2.53 if cut=='d' else -2.16)
    model={'duck':hist,'contacts':len(r.contacts),'cut':label}
    y*=p[:,None];x*=p[:,None]
    m=x+y
    for name,val in [('effects',x),('music',y),('master',m)]:
        assert np.isfinite(val).all() and np.max(np.abs(val))<1.
        sf.write(folder/(name+'.wav'),val,R,'PCM_24')
    mastering.encode_audio(folder/'master.wav',folder/'proof.m4a')
    after,total=mastering.decode_audio(folder/'proof.m4a')
    model['compiled']=mastering.scope(m)
    model['mastering_lufs']={k:round(mastering.loudness(z),4) for k,z in [('bed',y),('effects',x)]}
    model['aac']=mastering.ffmeter(folder/'proof.m4a')
    model['residual']=float(np.max(np.abs(read(folder/'effects.wav')+read(folder/'music.wav')-read(folder/'master.wav'))))
    model['correlation']=float(np.corrcoef(after.T)[0,1])
    model['hash']={p.name:sha(p) for p in folder.iterdir() if p.suffix in ('.wav','.m4a')}
    print(model,flush=True)
    save(folder/'cues.json',r.contacts)
    save(folder/'notes.json',model)
    print(guard.report(P),'aac delay',total-N,'padding samples. Time',time.perf_counter()-start)
    if check!='brief':
        for name,results in [('matches',signal_check(r,after)),('isolated',signal_check(r,x)),
                          ('reconstituted',compare_full(m,after,r.contacts))]:
            model[name]=report(name,results)
            save(folder/(name+'.json'),results)
        save(folder/'notes.json',model)
        print('Measured all',len(r.contacts),'timings in',time.perf_counter()-start)
if __name__=='__main__':monitor(*sys.argv[1:])

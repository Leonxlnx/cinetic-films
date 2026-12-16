"""Internal mix diagnostic for the input sound and its surrounding music.
A local mono comparison. This is separate from direct matching of the real AAC,
which uses stereo waveforms and never subtracts the score.
"""
from cuecheck import *
from PIL import Image,ImageDraw,ImageFont
import json
BLOCK=1024
STEP=96
EDGES=[230.,430.,800.,1420.,2550.,4210.,7600.]
BANDS=np.fft.rfftfreq(BLOCK,1./FS)
SLOTS=[(BANDS>=x)&(BANDS<y) for x,y in zip(EDGES[:-1],EDGES[1:])]
WINDOW=np.hanning(BLOCK)
def power(mono):
    x=np.lib.stride_tricks.sliding_window_view(mono,BLOCK)[::STEP]
    h=np.fft.rfft(x*WINDOW,axis=1)
    weights=np.abs(h)**2
    scale=2./((WINDOW**2).sum()*BLOCK)
    energy=np.stack([weights[:,j].sum(axis=1) for j in SLOTS],axis=1)*scale
    return 10.*np.log10(energy+1.e-11)
def stereo_part(event,gain,left,right):
    x=event['ident'];start=event['start']
    signal0=np.load(FX/(x+'.npy'),allow_pickle=False)
    shaped=image_width(signal0,event['stereo_width'])*gain[start:start+len(signal0)]*ratio(event['mix_level'])
    out=np.zeros((right-left,2),'f4')
    begin=max(left,start)
    end=min(right,start+len(signal0))
    out[begin-left:end-left]=shaped[begin-start:end-start]
    return out
def local(y,gain,event):
    at=tick(event['frame'])
    assert at==event['start']+event['anchor']
    left=max(0,at-sec(.085))
    right=min(CLIP,at+sec(.159))
    fx=stereo_part(event,gain,left,right)
    summ=y[left:right].mean(axis=1)
    own=fx.mean(axis=1)
    other=summ-own
    quality=power(own)
    mask=power(other)
    diff=quality-mask
    times=(np.arange(len(quality))*STEP+BLOCK*.5+left-at)/48.
    width=35. if event['group']=='contact'else 79.
    near=(times>=-width*.7)&(times<=width)
    top=float(quality[near].max())
    loud=(quality>=max(top-11.,-56.))&near[:,None]
    scores=np.where(loud,diff+np.minimum(0.,quality-top+3.)*.45,-1.e6)
    if not loud.any():scores=np.where(near[:,None],quality,-1.e6)
    i,j=np.unravel_index(scores.argmax(),scores.shape)
    delay=round(float(times[i]),3)
    peak=np.unravel_index(np.where(near[:,None],quality,-1.e6).argmax(),scores.shape)
    n=peak[0]
    offset=round(float(times[n]),3)
    mid=rms(own)
    side=rms((fx[:,0]-fx[:,1])*.5)
    mono=db(mid)-db(np.sqrt(mid*mid+side*side))
    pad=sec(.017)
    review=own[max(0,at-left-pad):at-left+2*pad]
    x=other[max(0,at-left-pad):at-left+2*pad]
    plain=db(rms(review))-db(rms(x))
    return dict(ident=event['ident'],frame=event['frame'],group=event['group'],
       best_ms=delay,peak_ms=offset,band=int(j),contrast=round(float(diff[i,j]),2),
       local_level=round(float(quality[i,j]),2),mono_loss=round(float(mono),2),
       unweighted=round(float(plain),2),bands=[round(float(t),1)for t in diff[i]],
       cue_power=[round(float(t),1)for t in quality[i]])
def graphic(rows):
    paper='#f4f6fb';ink='#151930'
    board=Image.new('RGB',(1230,178+len(rows)*32),paper)
    g=ImageDraw.Draw(board)
    def face(size,kind='Text'):return ImageFont.truetype(str(H.parent/'assets'/(kind+'.ttf')),size)
    title,small,sans=face(35,'Semibold'),face(14),face(17,'Display')
    g.text((41,21),'Point to it.     Mono sound check',font=title,fill=ink)
    g.text((43,76),'Strongest local bands in the decoded AAC. The darker blue cells indicate clearer space around the gesture.',font=sans,fill=ink)
    for x,label in [(42,'Frame'),(126,'Mark'),(275,'Local peak'),(428,'Mono change'),(588,'Best band'),(741,'230 Hz'),(1085,'7.6 kHz')]:
        g.text((x,119),label,font=small,fill='#696d7e')
    for i,r in enumerate(rows):
        y=153+32*i
        if i%2==0:g.rectangle((25,y-3,1204,y+24),fill='#e8ecf7')
        g.text((42,y),str(r['frame']),font=sans,fill=ink)
        g.text((126,y),r['ident'],font=sans,fill=ink)
        g.text((275,y),f"{r['peak_ms']:+.1f} ms",font=sans,fill=ink)
        g.text((428,y),f"{r['mono_loss']:.1f} dB",font=sans,fill=ink)
        g.text((588,y),f"{r['contrast']:+.1f} dB",font=sans,fill=ink)
        for j,(db0,contrast) in enumerate(zip(r['cue_power'],r['bands'])):
            weight=max(0.,min(1.,(db0+64.)/22.))*max(0.,min(1.,(contrast+23.)/27.))
            tint=tuple(round(x*(1.-weight)+z*weight)for x,z in zip((218,225,239),(36,73,203)))
            x=741+68*j
            g.rectangle((x,y,x+64,y+20),fill=tint)
    board.save(V/'hearing.png')
def inspect_bands():
    y=decode(CACHE/'aac-trial.m4a')[:CLIP]
    gain=np.load(CACHE/'gain.npy',allow_pickle=False)
    items=load(H/'levels.json')
    rows=[]
    for event in items:
        room()
        rows.append(local(y,gain,event))
    save(SEE/'mono-bands.json',rows)
    graphic(rows)
    print('local band balance',[(r['ident'],r['contrast'])for r in sorted(rows,key=lambda z:z['contrast'])[:9]])
    print('largest phase loss',[(r['ident'],r['mono_loss'])for r in sorted(rows,key=lambda z:z['mono_loss'])[:9]])
    print('local contact peaks',[(r['ident'],r['peak_ms'])for r in rows if r['group']=='contact' and abs(r['peak_ms'])>=17.])
if __name__=='__main__':inspect_bands()

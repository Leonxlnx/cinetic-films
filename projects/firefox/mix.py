"""Field-recorded mechanics and hydrophones against the edit of Garage Baker.

The light mouse mechanism is the near sound. Water colour is cut from three
hydrophones, with a different scale and horizon for each movement.
"""
from score import *
from dataclasses import dataclass,asdict,replace
from functools import lru_cache as memo
from scipy import signal,ndimage
import json
import soundfile as sf
import pyloudnorm as pyln
import math
FS_PER_FRAME=FS//60
assert FS_PER_FRAME==800
def dB(db):return 10**(db*.05)
def log(x):return 20*np.log10(max(1.e-10,float(x)))
def peak(x):return float(np.max(np.abs(x)))
def pk(x):return round(log(peak(x)),2)
def idx(ms):return round(ms*.001*FS)
def ms(samples):return samples*1000./FS
def spect(x):
    return float(np.mean(x*x)**.5)
meter=pyln.Meter(FS)
def lu(x):return meter.integrated_loudness(x)
def constant(x,level):return x*(dB(level)/max(1e-10,peak(x)))
def trim(x,start,end,fin=4,fout=12):
    a=x[start:end].copy()
    i=max(0,min(idx(fin),len(a)//2))
    j=max(0,min(idx(fout),len(a)//2))
    if i:a[:i]*=np.sin(np.linspace(0,np.pi/2,i))**2
    if j:a[-j:]*=np.cos(np.linspace(0,np.pi/2,j))**2
    return a
@memo(7)
def source(key):
    path=ROOT/'sounds'/(key+'.mp3')
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),'-vn','-t','40','-ar',str(FS),'-ac','1','-f','f32le','-']
    return np.frombuffer(sp.check_output(cmd),'<f4').copy()
@memo(60)
def eq(hp,lp):
    return signal.butter(2,[hp,lp],btype='bandpass',fs=FS,output='sos')
def space(x,pan,level):
    # Constant-power sound stage. Keep all details coherent in mono.
    p=(pan+1)*np.pi*.25
    return constant(x,level)[:,None]*np.array([np.cos(p),np.sin(p)],np.float32)[None,:]
@dataclass
class Spot:
    f:int
    action:str
    take:str
    pivot:float
    before:float
    after:float
    peak_db:float
    pan:float=0
    delay:float=0
    speed:float=1.
    hp:float=125
    lp:float=11650
    fade_in:float=3
    fade_out:float=27
    reverse:bool=False
    witness:bool=False
    send:float=-80
def mouse(f,name,pivot,level,pan,delay=0,tail=190,lp=12800):
    return Spot(f,name,'clicks',pivot,20,tail,level,pan,delay,1,145,lp,4,19,False,True,-27)
def wet(f,name,pivot,pre,tail,peak_db,pan,rate=1,delay=0,take='drops',hp=140,lp=9300,fade=(12,58),reverse=False,send=-25):
    return Spot(f,name,take,pivot,pre,tail,peak_db,pan,delay,rate,hp,lp,*fade,reverse,False,send)
def lift_spots():
    return [
     wet(298,'A side view',1105,185,550,-21.5,-.17,.92,-33,'submerge',84,2800,(115,270)),
     mouse(380,'Pop out this video',1535,-10.65,.16,-1.7),
     wet(386,'Surface tension',168,62,218,-16.3,.15,.86,-4,'bubbles',95,2850,(17,68)),
     wet(410,'Lift away from the tab',1784,524,265,-20.4,.09,1.31,-5,'submerge',80,2700,(350,165),True),
     wet(433,'Float into place',9197,77,267,-16.4,.23,.69,3.8,hp=290,lp=6200,fade=(47,104),send=-18),
     mouse(487,'Open the toolbar menu',301,-14.1,-.04,.8,184,12100),
     mouse(567,'Turn on Vertical Tabs',4232,-12.1,-.03,-1.3,196),
     wet(596,'First row drops',2036,77,211,-22.3,-.24,1.54,10,'bubbles',163,3300,(21,60)),
     wet(615,'The tab row turns the corner',12174,323,454,-18.0,-.17,.88,-4,'drops',300,7500,(76,104),send=-19),
     mouse(675,'Open Field guides',2962,-13.2,-.12,1.2,176,11200),
     wet(687,'Four guide tabs settle',1148,76,187,-22.1,-.11,1.33,6,'bubbles',190,3200,(20,78)),
     mouse(742,'Choose Ocean zones',6968,-12.0,-.06,-.6,178,13200),
     wet(756,'Descend through the water column',9951,443,971,-18,-.03,.82,-24,'submerge',66,3650,(236,489),False,-27),
     wet(813,'Reach 3,700 metres',6064,117,356,-19.5,-.11,.79,-2,'drops',260,7300,(50,150),False,-18),
    ]
def discovery():
    return [
       mouse(83,'Open Dive films',301,-10.65,.012,-1.3,178),
       wet(103,'Enter the dive',2036,243,438,-21.8,-.1,.86,-4,'bubbles',79,3180,(143,271)),
       wet(218,'See the extended tentacles',18223,225,607,-21.0,-.076,1.08,-8,'submerge',68,3900,(175,350)),
    ]
def research():
    return [
       mouse(863,'Check the plankton library',12359,-11.8,-.15,-.4,183),
       mouse(917,'Visit the jellyfish gallery',4232,-11.9,-.15,.45,186),
       mouse(970,'Open the French field guide',301,-11.8,-.15,-1.7,167),
       wet(981,'Open the illustrated index',22574,108,222,-23.25,-.13,1.27,3,'drops',300,5190,(74,149)),
       mouse(1128,'Open page translation',2962,-10.8,.14,.4,176),
       mouse(1254,'Translate to English',1535,-10.5,.075,-.67,202),
       wet(1289,'The page changes language',12810,81,250,-20.3,.10,1.38,-7,'drops',390,4600,(69,128),True,-26),
       # The short piano break has air. Only the sound of the controls remains.
       mouse(1426,'Back to tab',6968,-13.75,.004,-.55,168,9330),
       mouse(1495,'Collapse the sidebar',12359,-16.2,-.12,.8,184,9030),
       mouse(1545,'Open the tab menu',301,-15.35,-.145,.4,166,8950),
       mouse(1620,'Add Split View',4232,-13.9,-.081,-.8,182,10500),
       mouse(1708,'Put the guide beside the recording',6968,-13.2,.122,1.4,170,10130),
    ]
def compare():
    return [
       wet(1722,'See two pages at once',18539,205,600,-21.7,0,1.33,-2,'submerge',76,3970,(82,300)),
       mouse(1764,'Take hold of the divider',1535,-10.9,.024,.42,65),
       mouse(1814,'Release the divider',1685,-14.5,.024,-.69,65),
       wet(1830,'Line up the two bells',11757,68,310,-18.95,-.021,.76,-1.2,'drops',200,8300,(48,177),False,-16),
       mouse(1937,'Pause the recording',2962,-11.7,-.165,.75,174),
       mouse(2018,'Reveal the genus',5419,-10.1,.104,-.46,187,10100),
       wet(2043,'Crossota',22473,125,287,-18.5,.069,.89,2.4,'drops',260,7300,(84,166),False,-21),
    ]
def preserve():
    return [
       mouse(2152,'Take a screenshot',12359,-11.0,.07,-.38,185),
       mouse(2202,'Start the custom region',301,-12.1,-.03,.33,70),
       wet(2233,'Open the square selection',4950,371,355,-24,.056,1.12,-29,'bubbles',147,2690,(225,203),True),
       mouse(2265,'Finish the selection',424,-11.5,.096,.2,76),
       mouse(2361,'Copy the plate',6968,-10.6,.01,.16,158),
       mouse(2398,'Switch to Dive log',4232,-12.8,-.1,-.38,177,10600),
       mouse(2450,'Place the insertion point',301,-14.25,.04,-1.2,170,9500),
       Spot(2469,'Hold Control','key3',15,14,190,-15.6,-.11,.85,1,145,11210,2,17,False,True,-27),
       Spot(2475,'Paste into the entry','key9',12,11,177,-10.65,-.035,.39,1,145,12850,2,20,False,True,-25),
       wet(2494,'Save the observation',9197,77,264,-17.5,.095,.85,3.8,hp=290,lp=6800,fade=(47,107),send=-18),
    ]
def prior():
    return sorted(discovery()+lift_spots()+research()+compare()+preserve(),key=lambda z:z.f)
def revision(spots):
    # Mix C. Let the mechanical contact through the breakbeat. Preserve the
    # much smaller gestures during the short solo-piano passage.
    levels={
      83:1.55,103:2.6,218:1.8,298:1.45,
      380:.8,487:1.9,567:1.35,675:1.5,742:1.2,
      813:.6,863:.66,917:.9,970:.9,1128:.9,1254:.85,
      1764:2.7,1814:4.15,1830:.65,1937:1.85,2018:1.6,
      2152:1.5,2202:2.25,2233:2.8,2265:.5,2361:1.85,
      2398:2.55,2450:2.9,2469:3.1,2475:1.45,2494:.65}
    return [replace(s,peak_db=s.peak_db+levels.get(s.f,0)) for s in spots]
def library():
    return revision(prior())
def spot_raw(s):
    buf=source(s.take)
    pivot=idx(s.pivot)
    a=pivot-idx(s.before)
    b=pivot+idx(s.after)
    assert a>=0 and b<=len(buf),(s.take,a,b,len(buf))
    return buf[a:b].copy(),pivot-a
def contact(s):
    raw,p=spot_raw(s)
    if s.reverse:
        raw=raw[::-1].copy()
        p=len(raw)-1-p
    x=trim(raw,0,len(raw),s.fade_in,s.fade_out)
    if s.speed!=1:
        n=round(len(x)/s.speed)
        x=signal.resample(x,n)
        p=round(p/s.speed)
    x=signal.sosfilt(eq(s.hp,s.lp),x).astype(np.float32)
    y=space(x,s.pan,s.peak_db)
    return y,p
def place(out,sound,frame,pivot_samples,offset_ms=0):
    v=frame*FS_PER_FRAME+idx(offset_ms)-pivot_samples
    a=max(0,v);b=min(len(out),v+len(sound))
    if b>a:out[a:b]+=sound[a-v:b-v]
def room(x):
    # Short, discrete reflections, 18 to 103 ms. The high-cut recedes rapidly.
    y=np.zeros_like(x)
    for i,(l,r,g) in enumerate([(18.6,22.3,.84),(33.7,30.1,.61),(48.6,47.5,.51),(77.2,64,.33),(94.1,103.3,.20)]):
        for j,dt in enumerate([l,r]):
            p=idx(dt)
            y[p:,j]+=g*x[:-p,(i+j)%2]
    return signal.sosfilt(eq(255,5830),y,axis=0).astype(np.float32)
def foley(spots):
    direct=np.zeros((FS*45,2),np.float32)
    early=np.zeros_like(direct)
    for s in spots:
        dry,p=contact(s)
        place(direct,dry,s.f,p,s.delay)
        if s.send>-60:place(early,dry*dB(s.send),s.f,p,s.delay)
    return direct+room(early)
def safety(x,ceiling=-1.98):
    level=np.abs(x).max(axis=1)
    linked=ndimage.maximum_filter1d(level,size=idx(9.3),mode='nearest')
    ratio=np.minimum(1,dB(ceiling)/np.maximum(linked,.001))
    g=ndimage.uniform_filter1d(ratio,size=idx(7),mode='nearest')
    return x*g[:,None],float(g.min())
def master(program,target=-14.55):
    shift=target-lu(program)
    level=dB(shift)
    limited,gr=safety(program*level)
    measured=lu(limited)
    if abs(measured-target)>.055:
        level*=dB(target-measured)
        limited,gr=safety(program*level)
        measured=lu(limited)
    return limited,{'lufs':round(measured,3),'sample_peak_dbfs':pk(limited),'gain_db':round(log(level),3),'reduction_max_db':round(-log(gr),3)}
def audition(name='mix-A',cues=None,preview=True):
    guard.budget(ROOT,10)
    path=ROOT/'cuts'/(name+'.wav')
    spots=cues or library()
    music=source_edit('D')
    score_loud=lu(music)
    print('Music',round(score_loud,3),'dB peak',pk(music),flush=True)
    music*=dB(-14.76-score_loud)
    fx=foley(spots)
    program=music+fx
    out,result=master(program)
    print('Sound design',round(lu(fx),3),'dB peak',pk(fx),'Mix',result,flush=True)
    sf.write(path,out,FS,subtype='PCM_24')
    records={'score':'D','score_lufs':score_loud,'design_lufs':lu(fx),'output':result,'events':[asdict(s) for s in spots]}
    path.with_suffix('.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
    if preview:
        for i in range(0,45,8):
            wav(ROOT/'refs'/f'{name}-{i}.wav',out[i*FS:(i+8)*FS],22050,1)
        for i in range(0,45,8):
            wav(ROOT/'refs'/f'{name}-fx-{i}.wav',constant(fx[i*FS:(i+8)*FS],-2),22050,1)
    return path
if __name__=='__main__':audition(sys.argv[1] if len(sys.argv)>1 else 'mix-lock')


"""Score, process and encode the approved music edit and cue stems once."""
from storysound import *
from listening import put,TAKES,meters,contacts,meter_points,read_program
import pyloudnorm as pyln
def LUFS(x):
 return float(pyln.Meter(RATE).integrated_loudness(x))
def waveform(path,data):
 assert np.isfinite(data).all()
 sf.write(path,data,RATE,subtype='FLOAT')
def limit(x,headroom=-1.73):
 # Compute actual peaks at four phases in small overlapping windows.
 # Enclose each true-peak crest with a smooth look-ahead gain instead
 # of clipping to the codec boundary.
 from scipy.ndimage import maximum_filter1d,gaussian_filter1d
 cap=dB(headroom)
 interval=RATE//250
 measured=np.zeros(N//interval,np.float64)
 for k in range(0,N,RATE):
  start=max(0,k-interval)
  stop=min(N,k+RATE+interval)
  q=signal.resample_poly(x[start:stop],4,1,axis=0,window=('kaiser',8.4))
  val=np.max(np.abs(q[4*(k-start):4*(k-start+RATE)].reshape(-1,4*interval,2)),axis=(1,2))
  measured[k//interval:k//interval+250]=val
 delta=np.maximum(0,dbv(measured/cap))
 lead=maximum_filter1d(delta,size=5)
 hold=maximum_filter1d(delta,size=15,origin=5)*.686
 smooth=gaussian_filter1d(np.maximum(lead,hold),sigma=1.28)
 m=np.maximum(smooth,delta)
 gain=dB(-np.interp(np.arange(N)/interval,np.arange(len(m))+.5,m))
 return x*gain.astype('float32')[:,None],dict(raw_true_peak=round(float(dbv(measured.max())),3),reduction=round(float(m.max()),3),average=round(float(m.mean()),5),affected_blocks=int((m>.1).sum()))
def render_tag(tag='mix',edition='E',trim=0):
 fx=np.zeros((N,2),'float32')
 ducks=np.zeros(N,np.float32)
 guard.budget(ROOT,10)
 TAKES.mkdir(exist_ok=True)
 marks=score()
 put(ROOT/'cues.json',[m.cue() for m in marks])
 print('Building',tag,'music edit',edition,'mark count',len(marks),flush=True)
 tally=[]
 for m in marks:
  m.in_mix(fx)
  m.gain(ducks)
  waveform(TAKES/f'{m.frame:04d}.wav',m.take.data)
  tally.append(dict(**m.cue(),hit=m.take.k,start=FRAME*m.frame-m.take.k,end=FRAME*m.frame-m.take.k+len(m.take.data),peak=round(float(dbv(peak(m.take.data))),2),peak24ms=round(float(dbv(peak_short(m.take.data))),2)))
 put(DIR/'take_samples.json',tally)
 fx+=room(fx)
 waveform(DIR/'foley.wav',fx)
 bed=phrases(edition)
 t=row(N)
 # Let the unaccompanied bass occupy the opening, slightly ease the dense
 # second front and the last two pickup beats without cutting off the chord.
 curve=np.interp(t/B,[0,3,7,8,21,24,39,40,47,51,55,56,63,64,71,72,89,90,91.85,92,98],
 [1.01,1.05,.86,0,0,-.18,-.34,-.04,.41,0,0,-.1,-.28,-.38,-.3,-.08,-.09,-.59,-.53,.39,.39])
 curve-=np.interp(t*60,[1765,1788,1839,1862],[0,1.74,1.74,0])
 music=bed*dB(curve-ducks).astype('float32')[:,None]
 out=(music+fx*dB(trim)).astype('float32')
 print('Bed, marks, together RMS',*[round(float(dbv(RMS(q))),2) for q in (music,fx,out)],flush=True)
 measure=LUFS(out)
 zoom=-14.41-measure
 master,report=limit(out*dB(zoom))
 print('raw loudness',measure,'gain',zoom,report,flush=True)
 target=DIR/f'{tag}.m4a'
 wav=DIR/f'{tag}.wav'
 waveform(wav,master)
 subprocess.run(['ffmpeg','-hide_banner','-nostdin','-v','error','-y','-threads','1','-filter_threads','1','-i',str(wav),'-map','0:a:0','-map_metadata','-1','-c:a','aac','-aac_coder','twoloop','-b:a','256k','-ar','48000','-ac','2','-threads','1','-movflags','+faststart',str(target)],check=True)
 program=read_program(target)
 meter=meters(target)
 collapse=LUFS(stereo(mono(program)))
 print('encoded',meter,'mono',round(collapse,2),flush=True)
 put(DIR/f'{tag}-master.json',dict(edition=edition,clock='6/13',joints=music_set()[edition],pre_lufs=measure,gain=zoom,peak=report,delivery=meter,mono_lufs=round(collapse,3),samples=len(program)))
 contacts(target,tag,2700)
 return target
if __name__=='__main__':render_tag(*sys.argv[1:3],**({'trim':float(sys.argv[3])} if len(sys.argv)>3 else {}))

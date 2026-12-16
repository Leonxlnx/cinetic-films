from get import *
import subprocess as sp
from scipy import signal
from scipy.io.wavfile import write
import numpy as np
takes={
'1727':'slow-macbook-keyboard-2-s1727.html',
'1738':'macbook-pro-trackpad-single-click-s1738.html',
'2891':'flight-bird-1-s2891.html'}
def loadtake(id,slug):
 url='https://bigsoundbank.com/'+slug
 n='kbdFX' if id=='1727' else id
 s=page(n,url)
 if not s:return
 a=s.get_text(' ',strip=True)
 print(s.title.text[:77],a[a.find('CC0'):a.find('CC0')+60])
 if 'CC0' not in a:
  print('No terms');return
 u=re.search(r'"contentUrl"\s*:\s*"(https://bigsoundbank.com/UPLOAD/[^"]+?\.wav)"',str(s))
 if not u:return
 source=u[1]; print(source)
 f=fetch(id+'.wav',source,'private')
 if not f:return
 y=np.frombuffer(sp.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(f),'-ac','1','-ar','16000','-f','f32le','-']),np.float32)
 samples=np.abs(y[:len(y)//16*16].reshape(-1,16)).max(axis=1)
 peaks=signal.find_peaks(samples,distance=171,height=.14*samples.max())[0]
 print('peaks',[int(i) for i in peaks[:32]],'duration',len(y)/16000.,'peak',float(samples.max()))
 write(proj/'proof'/f'{id}.wav',16000,np.int16(np.clip(y[:13*16000]*.87/samples.max(),-1,1)*32766))
if __name__=='__main__':
 for id,slug in takes.items():loadtake(id,slug)
 from score import sample_edits
 sample_edits()

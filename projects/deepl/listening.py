"""Compact private listening cues and measured notes. Never reused in output."""
from paper import ROOT,guard
import numpy as np
from pathlib import Path
import subprocess as sp
from scipy import signal
import soundfile as sf
def read(k,rate=18000):
 return np.frombuffer(sp.check_output(['ffmpeg','-hide_banner','-nostats','-loglevel','error','-threads','1','-i',str(ROOT/'sound'/k),'-vn','-ar',str(rate),'-ac','1','-f','f32le','-']),dtype='<f')
def note(clip,rate):
 v=np.max(np.abs(clip))
 i=np.argmax(np.abs(clip)>.05*v)
 j=np.argmax(np.abs(clip))
 k=len(clip)-np.argmax(np.abs(clip[::-1])>.05*v)
 peaks=signal.find_peaks(np.abs(clip),height=.22*v,distance=.113*rate)[0]
 print(f'peak {v:0.2f}, first above -26 dB {i/rate:0.4f}, main {j/rate:0.4f}, ends {k/rate:0.4f} s', [round(float(p)/rate,3) for p in peaks][:30])
def make():
 guard.budget(ROOT,10)
 rate=18000
 cl=read('skyscraper-samba.mp3',rate=rate)
 b=round(rate*60/135*4)
 print('bar',b);print('first')
 note(cl[:b],rate)
 print('close')
 note(cl[47*b:],rate)
 for j,parts in enumerate([[(0,1.88),(8,1.8),(15,2.4)],[(23,2.5),(30,2.4),(36,1.5)],[(39,2),(44,1.65),(47,1.8)]]):
  q=[]
  for start,length in parts:
   i=round(start*b);n=round(length*b)
   y=cl[i:i+n].copy()
   y[:90]*=np.linspace(0,1,90);y[-576:]*=np.linspace(1,0,576)
   q.extend([y,np.zeros(round(.22*rate))])
  sf.write(ROOT/'review'/f'bars{j}.wav',np.concatenate(q),rate)
 q=[]
 for k in ['heavy.mp3','flick.mp3']+[f'typewriter{j}.wav' for j in range(1,9)]:
  c=read(k,rate)
  print(k,round(len(c)/rate,3),end='   ');note(c,rate)
  if k=='flick.mp3':c=c[:round(rate*3.35)]
  q.extend([c*.75/np.max(np.abs(c)),np.zeros(round(.22*rate))])
 sf.write(ROOT/'review'/'cuts.wav',np.concatenate(q),rate)
if __name__=='__main__':make()

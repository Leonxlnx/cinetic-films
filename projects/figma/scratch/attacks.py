"""Measure recorded contact relative to each cue mark without decoding the music."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import guard
guard.gentle()
import json, csv, soundfile as sf, numpy as np
ROOT=Path(__file__).resolve().parents[1]
F=ROOT.parents[1]/'film'/'sound'
memo={}
rows=[]
for item in json.loads((ROOT/'cues.json').read_text()):
    if item['role']=='Music':continue
    key=item['recording']
    p=next(p for p in (ROOT/'private'/key,ROOT.parent/'assets'/key,F/key) if p.exists())
    sr=sf.info(p).samplerate
    begin,end=item['sourceRange']
    if end>sf.info(p).duration+.001:print('short source',key,end,sf.info(p).duration)
    h=item['sourceAttack']
    low=max(begin,h-.105);high=min(end,h+.136)
    z,_=sf.read(p,always_2d=True,start=round(sr*low),stop=round(sr*high),dtype='float32')
    if item['reverse']:z=z[::-1]
    n=max(1,round(sr*.001*item['speed']))
    z=z[:len(z)//n*n]
    rms=np.sqrt((z*z).mean(1).reshape(-1,n).mean(-1))
    idx=round(((high-h) if item['reverse'] else (h-low))*sr/n)
    hit=int(np.argmax(rms))
    threshold=float(rms[hit])*.235
    start=int(np.where(rms>threshold)[0][0])
    rows.append([item['role'],key,item['frame'],round((start-idx)*.001*60,2),round((hit-idx)*.001*60,2),item['rms']])
with (ROOT/'scratch'/'recorded-attack.csv').open('w',newline='') as fp:
    writer=csv.writer(fp)
    writer.writerow(['role','file','intended frame','first arrival delta','short peak delta','target intensity'])
    writer.writerows(rows)
for row in rows:
    if row[1] in ('tennis.mp3','2073.wav','smash.mp3','dribble.mp3','catch.mp3','1111.wav','2534.wav','3124.wav'):
        print('%-23s %4d  %+6.2f  %+6.2f'%(row[0],row[2],row[3],row[4]))

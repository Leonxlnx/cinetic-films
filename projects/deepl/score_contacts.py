"""Add a timing observation from the existing score without touching audio.

The return to white is on the bright attack immediately before frame 934.
This module extracts a fresh reference from the isolated music at that point.
It preserves the previously established isolated cues and the released mix.
"""
from paper import ROOT,guard
import os,json
import numpy as np
from pathlib import Path
CUES={
 800:'Sie stays selected as the German answer comes forward',
 880:'“your” replaces “Sie” between the two blue folds',
 934:'The white editor opens around “oldest friend?”',
 974:'“Formal” rises out of the selected option'}
SOURCE=ROOT/'work/mix1'
def refresh():
 import mixroom as m
 db=SOURCE/'registered.json'
 probes=SOURCE/'probes.npz'
 entries=json.loads(db.read_text('utf-8'))
 labels={x['frame']:x['action'] for x in entries}
 with np.load(probes) as refs:
  if all(labels.get(i)==v for i,v in CUES.items()) and 'hit934' in refs:return
  traces={k:refs[k].copy() for k in refs.files}
 guard.budget(ROOT,10)
 music=m.bed(variant=5)
 music*=m.db(m.music_curve())[:,None]
 left=m.secs(.072);right=m.secs(.213)
 for item in entries:
  frame=item['frame']
  if item['source']=='edited score':
   t=item['recorded_sample']
   assert np.array_equal(traces['hit'+str(frame)],music[t-left:t+right]),frame
  if frame in CUES:item['action']=CUES[frame]
 k=m.note_onset(music,933+1/3)
 assert abs(k-934*800)<800,k
 traces['hit934']=music[k-left:k+right].copy()
 entries=[row for row in entries if row['frame']!=934]
 entries.append(dict(frame=934,action=CUES[934],source='edited score',ref=left,
                      recorded_sample=k,program_ms=round(1000*k/m.S,4)))
 entries.sort(key=lambda i:i['frame'])
 assert len(entries)==35
 tmp=SOURCE/'probes-edited.npz'
 np.savez(tmp,**traces)
 os.replace(tmp,probes)
 m.write_json(db,entries)
 y=m.read(SOURCE/'program.m4a')[:m.N]
 matches=m.direct(y,SOURCE)
 m.write_json(SOURCE/'early-hits.json',matches)
 print('Additional score attack',k,'samples',k/800,'frames',flush=True)
 print(next(v for v in matches if v['frame']==934),flush=True)
if __name__=='__main__':refresh()


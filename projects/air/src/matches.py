from audio import *
def direct_rows(program,report):
 guard.budget(proj)
 skill=Path(os.environ.get('CINETIC_SCRIPTS',Path(__file__).resolve().parents[3]/'cinetic-studio'/'scripts'))
 sys.path.insert(0,str(skill))
 import stage
 rows=[]
 for cue in session()[0]:
  dry,start,peak=take(cue)
  hit=(peak-start)/SR
  row=stage.find_hit(program,dry,cue['frame']/60.,hit,.085)
  rows.append(dict(frame=cue['frame'],action=cue['action'],**row))
  if report:print(f"{cue['frame']:04d} {row['delay_ms']:6.2f} ms  {row['correlation']:.3f}  {row['evidence']}",flush=True)
 return rows
def run(path,location):
 rows=direct_rows(slice48(path),True)
 location.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
 return rows
def secondary(path,location,direct=None):
 """Separate, model-assisted estimate. Never promotes a hit in the direct report."""
 guard.budget(proj)
 measured=slice48(path)[:N]
 gain=-14.65-meter(private/'balance-temp.wav')[0]
 bed=edit(decode(),0)*duck_profile()[:,None]*db(gain)
 assert bed.shape==measured.shape
 # The bed has no effects or reconstructed transients. Do not fit a time offset.
 remainder=measured-bed
 rows=direct_rows(remainder,False)
 # A second control has the music alone with no added recording of any kind.
 # Equal offsets here indicate a possible musical source for a direct peak.
 control=direct_rows(bed,False)
 same=[] if direct is None else [v['frame'] for v,c in zip(direct,control) if v['delay_ms']==c['delay_ms']]
 summary={k:sum(r['evidence']==k for r in rows) for k in ('match','weak','ambiguous')}
 late=[r['frame'] for r in rows if r['evidence']=='match' and abs(r['delay_ms'])>1000./60.]
 tail=slice(40*SR,N)
 description='Model-assisted only. The reconstructed music bed, with its gain automation, was subtracted from the decoded program. The same 85 ms source search was repeated on that residual without fitting offsets.'
 report=dict(method=description,program=path.name,music_gain_db=round(gain,3),
     tail_start_s=40,tail_pcm_peak_difference=float(np.max(np.abs(slice48(private/'mix.wav')[tail]-bed[tail]))),
     tail_decoded_peak_difference=float(np.max(np.abs(remainder[tail]))),
     summary=summary,matched_outside_one_picture_frame=late,results=rows,
     control_description='Same search on the music bed alone. A timing coincidence can indicate that the search picked out the music.',
     identical_delays_to_direct=same,music_only_control=control)
 location.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Separate music-subtraction test',summary,'review',late,flush=True)
 return report
if __name__=='__main__':
 test='--test' in sys.argv
 run(private/'mix.wav' if test else proj/'final.mp4',proof/'matches-preview.json' if test else proj/'matches.json')

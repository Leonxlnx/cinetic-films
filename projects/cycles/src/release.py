"""Deterministic local reconstruction with a single serial gate for every heavy step.

Commands: inspect, sound, proof, preview, review, master, verify. Output files stay inside this project.
"""
from render import guard,proj,probe,jsonfile,digest,Path,sys,json,sp,CUTS,run,AUDIO
from zipfile import ZipFile
from obtain import assets,ref,private,proof
import datetime

POSTER=2079
def integrity():
 files=[private/'t424.mp3',ref/'t424.html',ref/'Linear-Brand-Assets.zip']
 for code in ('2240','2842','0362','0025','2650','0164'):
  files.extend([private/('fx'+code+'.wav'),ref/('fx'+code+'.html')])
 files.extend(assets/n for n in ('Inter.ttf','Inter-OFL.txt','PlexMono-Regular.ttf','Plex-OFL.txt'))
 table=[]
 for path in files:
  record=json.loads(path.with_name(path.name+'.source.json').read_text(encoding='utf-8-sig'))
  if digest(path)!=record['sha256']:raise ValueError('Check the local source '+path.name)
  table.append({'name':path.name,'bytes':path.stat().st_size,'sha256':record['sha256'],'source':record['source']})
 with ZipFile(ref/'Linear-Brand-Assets.zip') as archive:
  target=assets/'wordmark-light.svg'
  if target.read_bytes()!=archive.read(target.name):raise ValueError('The signature must use the original paths')
  table.append({'name':target.name,'bytes':target.stat().st_size,'sha256':digest(target),'source':'Linear-Brand-Assets.zip'})
 jsonfile(proj/'output'/'sources.json',table)
 print('sources',len(table),'verified',flush=True)
 return table

def plan():
 args=[sys.executable,'-B',str(proj.parent.parent/'cinetic-studio'/'scripts'/'review.py'),
        '--plan',str(proj/'edit.json'),'--fps','60','--seconds','45']
 data=json.loads(sp.check_output(args))
 if data['questions']:print('Review questions',data['questions'])
 jsonfile(proof/'plan.json',data)
 print('plan',len(data['beats']),'beats',len(data['script']['lines']),'editorial units',
  data['script']['clear_seconds'],'clear seconds',flush=True)
 return data
def ingredients():
 # Atlas preparation and score writing both remain inside the serial gate.
 from material import ONE,atlas
 atlas(ONE)
 guard.budget(proj,10)
 from score import cut,version
 version('final-score',cut(),'concert',5.7,save=True)
 guard.budget(proj,10)
def check_score():
 data=json.loads((proj/'output'/'score-check.json').read_text(encoding='utf-8-sig'))
 assert data['edition']=='concert' and data['cue_gain']==5.7
 a=probe(AUDIO)['streams'][0]
 assert a['duration_ts']==2160000 and a['sample_rate']=='48000'
 assert a['codec_name']=='aac' and a['channels']==2 and a['start_pts']==0
 print('score',digest(AUDIO),data['decoded'],flush=True)
def main(action,poster):
 (proj/'output').mkdir(exist_ok=True)
 guard.budget(proj,10)
 integrity()
 plan()
 if action=='inspect':return
 if action=='sound':
  ingredients();check_score();return
 if action=='verify':
  from checkfilm import proof as audit
  audit(CUTS['master'],poster)
  return
 if action=='review':
  # A single bounded ticket in the shared queue. The difficult passage goes out first, then its
  # checked picture chapters join the rest of the film without being encoded a second time.
  check_score()
  excerpt=CUTS['proof']
  run(excerpt)
  print('scored proof ready',flush=True)
  from checkfilm import proof as audit,extra
  picks=[1532,1557,1589,1611,1630,1657,1697,1705,1728,1768,1798,1818,
         1855,1883,1906,1979,2054,2079,2098,2148,2255,2321,2392,2426]
  extra(excerpt,'scored-passage',picks,385)
  guard.budget(proj,10)
  print('complete 60 Hz preview',flush=True)
  cut=CUTS['preview']
  run(cut)
  print('preview ready',flush=True)
  audit(cut)
  return
 if action not in CUTS:raise ValueError('Choose inspect, sound, proof, preview, review, master or verify')
 check_score()
 cut=CUTS[action]
 run(cut)
 guard.budget(proj,10)
 from checkfilm import proof as audit
 audit(cut,poster if action=='master' else None)
if __name__=='__main__':
 main(sys.argv[1] if len(sys.argv)>1 else 'inspect',int(sys.argv[2]) if len(sys.argv)>2 else POSTER)

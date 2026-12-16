"""Write a local delivery receipt after the last inspection.

It is safe to rerun without encoding. Validate the public metadata and cue
sets against the finished report, and compare the chosen cover with the
lossless frame extracted by the strict presentation decoder.
"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import json,hashlib,re,subprocess
from fractions import Fraction
import cv2 as cv
cv.setNumThreads(1)
import folio

WORK=ROOT/'work'
FILES=('final.mp4','poster.jpg','proof.mp4','preview.mp4','credits.md','public.txt',
       'edit.json','cues.json','matches.json','details.json','README.md','WORK.md')

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def file(name):
 p=ROOT/name
 with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 return dict(bytes=p.stat().st_size,sha256=sha)
def clip(pass_name,files):
 note=read(WORK/(pass_name+'-verified.json'))
 inputs=read(WORK/(pass_name+'-build.json'))
 filename=pass_name+'.mp4'
 assert note['status']=='passed' and inputs['checks']=='passed'
 for field in ('bytes','sha256'):
  assert files[filename][field]==inputs[field]==note[field],(filename,field)
 streams=note['streams'];cad=note['cadence'];decode=note['decode']
 n=note['source_stop']-note['source_start']
 assert n==decode['decoded']==cad['packets']
 assert decode['strict_decode'] and not decode['blank_frames']
 return dict(frames=n,start=note['source_start'],end=note['source_stop'],
   dimensions=[streams['video']['width'],streams['video']['height']],
   duration=float(streams['duration']),picture_key=inputs['edit'],score_key=inputs['score'],
   copy_of_audio=note['meter'].get('stream_copy',False))
def links():
 reads=(ROOT/'public.txt').read_text(encoding='utf-8-sig').strip()
 credit=(ROOT/'credits.md').read_text(encoding='utf-8-sig')
 music=next(line for line in reads.splitlines() if 'Scott Buckley' in line)
 assert music in credit
 return reads,music
def plan():
 cues=read(ROOT/'cues.json')
 matches=read(ROOT/'matches.json')
 details=read(ROOT/'details.json')
 assert [(o['frame'],o['action']) for o in matches]==[(o['frame'],o['action']) for o in cues]
 dates=[o['frame'] for o in cues]
 assert dates==sorted(set(dates)) and all(type(f) is int and 0<=f<2700 for f in dates)
 assert all(o['evidence'] in {'match','weak','ambiguous'} for o in matches)
 assert 10<=len(details)<=15 and all(0<=f<2700 and 0<=x<1920 and 0<=y<1080 for f,x,y in details)
 edit=read(ROOT/'edit.json')
 reviewed=read(WORK/'line-review.json')
 assert edit[0]['frame']==0 and edit[-1]['kind']=='brand'
 proposed=[(o['frame'],o['line'],o['readable'],o['read_until']) for o in edit if 'line' in o]
 actual=[(o['frame'],o['line'],o['first'],o['until']) for o in reviewed['script']['lines']]
 assert proposed==actual
 return dict(plan_questions=reviewed['questions'],visible_lines=len(actual),contacts=len(cues),
       inconclusive=[o['frame'] for o in matches if o['evidence']!='match'],
       contacts_checked=details,first_still=edit[-1]['readable'])

def cover(files,note):
 poster=note['poster']
 for field in ('bytes','sha256'):assert files['poster.jpg'][field]==poster[field]
 full=cv.imread(str(ROOT/'poster.jpg'))
 frame=ROOT/'review/final/details'/(str(poster['frame'])+'.png')
 exact=cv.imread(str(frame))
 assert full.shape==exact.shape==(1080,1920,3)
 error=float(cv.absdiff(full,exact).mean())
 assert error<1.,error
 return dict(frame=poster['frame'],seconds=poster['frame']/60,mean_jpeg_error=round(error,6))

def sequence_clock(stream):
 """Read the actual progressive clock instead of treating a one-packet
 elementary-stream probe as a frame-rate measurement.
 """
 command=['ffmpeg','-hide_banner','-v','info','-threads','1','-i',str(ROOT/'final.mp4'),
    '-map','0:v:0','-an','-c:v','copy','-frames:v','1','-bsf:v','trace_headers','-f','null','-']
 flags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0
 raw=subprocess.run(command,capture_output=True,check=True,creationflags=flags).stderr.decode('utf-8','replace')
 keys=['num_units_in_tick','time_scale','fixed_frame_rate_flag','frame_mbs_only_flag',
       'video_full_range_flag','colour_primaries','transfer_characteristics','matrix_coefficients']
 header={}
 for key in keys:
  vals=set(int(v) for v in re.findall(r'\b'+key+r'\s+[01]+\s*=\s*(\d+)',raw))
  assert len(vals)==1,(key,vals)
  header[key]=vals.pop()
 assert header['fixed_frame_rate_flag']==header['frame_mbs_only_flag']==1
 assert header['video_full_range_flag']==0
 assert all(header[k]==1 for k in keys[5:])
 clock=Fraction(header['time_scale'],2*header['num_units_in_tick'])
 assert clock==Fraction(stream['avg_frame_rate'])==Fraction(stream['r_frame_rate'])==60
 header['progressive_fps']=float(clock)
 return header

def revision(files,summary):
 bundle=read(WORK/'binding.json')
 archived=read(WORK/'earlier.json')
 prior=read(ROOT/'earlier/work/delivery.json')
 packet=bundle['packet_comparison']
 assert bundle['staged']==files['final.mp4']['sha256']
 assert archived['master']==bundle['archive']['approved']==prior['files']['final.mp4']['sha256']
 assert files['poster.jpg']==prior['files']['poster.jpg']
 assert files['proof.mp4']==prior['files']['proof.mp4']
 assert summary['final']['picture_key']==summary['preview']['picture_key']
 assert summary['final']['score_key']==prior['picture']['final']['score_key']
 assert read(WORK/'preview-build.json')['derived_from']==bundle['staged']
 assert packet['outside_differences']==0 and packet['untouched']==2460
 assert packet['reprinted']==240 and packet['preserved_audio_packets']==2111
 assert sorted(map(int,packet['random_access']))==[753,873,993]
 assert packet['decoded_frames']==2700
 timing=read(WORK/'page-geometry.json')
 assert not timing['collisions']
 cue=next(o for o in read(ROOT/'matches.json') if o['frame']==934)
 assert cue['evidence']=='match'
 return dict(version='B',archive={k:archived[k] for k in ('files','bytes','version','master')},
   binding=packet,score_cue=cue,geometry_checks=len(timing['page'])+len(timing['returning']),
   held_space=timing['target']['gaps'],minimum_clearance=timing['min_clearance'],
   minimum_outer_margin=timing['min_outer_margin'])

def main():
 files={f:file(f) for f in FILES}
 summary={name:clip(name,files) for name in ('proof','preview','final')}
 assert summary['final']['picture_key']==folio.edit_key()
 assert summary['final']['score_key']==folio.composition_key()
 note=read(WORK/'final-verified.json')
 public,music=links()
 assert note['streams']['metadata']['description'].replace('\r\n','\n').strip()==public
 info=plan()
 assert info['first_still']==note['decode']['hold_first']
 result={'project':'Which you?','product':'DeepL Pro','status':'Independent study',
  'files':files,'picture':summary,'cover':cover(files,note),
  'technical':{'video':note['streams']['video'],'audio':note['streams']['audio'],
  'VUI':sequence_clock(note['streams']['video']),'container':note['streams']['layout'],
  'mix':note['meter'],'last_frame':note['signature'],'cadence':note['cadence']},
  'notes':info,'music_line':music,'revision':revision(files,summary)}
 (WORK/'delivery.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('Final',files['final.mp4'])
 print('Poster',files['poster.jpg'],result['cover'])
 print('Copy',info['visible_lines'],info['plan_questions'])
 print('Cues',info['contacts'],'weak or ambiguous',info['inconclusive'])
 print('Verified receipt written to work/delivery.json')

if __name__=='__main__':main()


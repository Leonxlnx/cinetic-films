"""Fingerprint the original inks, recorded sounds and working copy.

Standalone identity checks use local bytes only. No account or network is
needed. The editing receipt and current hashes are kept separately so a
deliberate change of source does not overwrite the original provenance.
"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import json, csv, hashlib, zipfile, subprocess
from importlib.metadata import version,PackageNotFoundError

LETTERS=['assembly','paper','front','overture','crease','controls','tongue','registers',
 'address','presswork','smallprint','fount','preferences','register_page','agreement','permutation',
 'chord','alternatives','gift','callback','binding','decision','glaze','castshadow',
 'curl','recipient','answerback','geometer','shutter']
ASSETS=['ref/inter.ttf','ref/roboto.ttf','ref/Icon.SwitchHorizontal.svg','ref/Icon.ChevronDown.svg',
 'ref/DeepL.svg']
SOUND=['sound/skyscraper-samba.mp3','sound/flick.mp3','sound/heavy.mp3']+[
 f'sound/typewriter{i}.wav' for i in range(1,9)]
SCORE=['band','desk','instrument','arrange','striker','mixroom']
PRODUCTION=['expose','build','verify','proofbook','isolate','cadenzas','phasecheck','transport','folio','signoff','comfort','native',
 'score_contacts','page_checks','bind_pages','replay_earlier']
RECORDS=['edit.json','public.txt','credits.md','ref/roboto-OFL.txt','ref/inter-OFL.txt']

def refs():
 with (ROOT/'ref/receipts.tsv').open('r',encoding='utf-8-sig',newline='') as f:
  return {name:{'retrieved':when,'sha256':sha,'bytes':int(length),'source':url}
          for when,name,sha,length,asked,url in csv.reader(f,delimiter='\t')}

def files(names):
 return [k+'.py' for k in names]
def original_checksum(x):
 with (ROOT/x).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def joined_hash(names):
 h=hashlib.sha256()
 for name in sorted(names):
  h.update((name+':').encode())
  h.update(original_checksum(name).encode())
 return h.hexdigest()
def motion_key():
 # Layout, artwork and optical size all affect the point velocities.
 return joined_hash(files(LETTERS)+ASSETS)
def edit_key():
 return joined_hash(files(LETTERS+['expose'])+ASSETS+['public.txt'])
def composition_key():
 return joined_hash(files(SCORE)+SOUND)

def local_versions():
 names='skia-python uharfbuzz fonttools numpy scipy opencv-python opencv-python-headless opencv-contrib-python opencv-contrib-python-headless soundfile pyloudnorm psutil'.split()
 active={'python':sys.version.split()[0]}
 for n in names:
  try:active[n]=version(n)
  except PackageNotFoundError:pass
 for n in ['ffmpeg','ffprobe']:
  args={'creationflags':subprocess.CREATE_NO_WINDOW} if sys.platform=='win32' else {}
  active[n]=subprocess.check_output([n,'-version'],**args).decode('utf-8','replace').splitlines()[0]
 return active

def record():
 original=refs()
 source=ROOT/'ref/DeepL.svg'
 with zipfile.ZipFile(ROOT/'ref/logo.zip') as archive:
  identity=[name for name in archive.namelist() if name.endswith('.svg') and
     archive.read(name)==source.read_bytes()]
 stock={}
 changed=[]
 for k in ASSETS+SOUND+RECORDS+files(LETTERS+SCORE+PRODUCTION):
  current=stock[k]={'sha256':original_checksum(k),'bytes':(ROOT/k).stat().st_size}
  if k in original:
   current['receipt']=original[k]
   if original[k]['sha256']!=current['sha256']:changed.append(k)
 result={'title':'Which you?','assets':stock,'press_archive_match':identity,
    'motion':motion_key(),'edit':edit_key(),'score':composition_key(),
    'changed_inputs':changed,'tools':local_versions()}
 dest=ROOT/'work/inputs.json'
 dest.parent.mkdir(parents=True,exist_ok=True)
 dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 return result
if __name__=='__main__':
 result=record()
 print('Recording',len(result['assets']),'inputs')
 print('Changed from saved receipt',result['changed_inputs'])
 print('Press signature',result['press_archive_match'])
 print('Versions',result['tools'])

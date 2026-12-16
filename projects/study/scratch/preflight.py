from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
sys.path.insert(0,str(ROOT))
import guard
guard.gentle()
import film,score
import json,hashlib
import soundfile as sf
from collections import Counter
class Dry(score.Studio):
    def __init__(self):self.rows=[]
    def place(self,t,action,key,before,after,attack,*args,**kwargs):
        self.rows.append(dict(t=t,action=action,key=key,attack_sample=score.at(t),low=before,high=after,point=attack))
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
dest=ROOT/'sources.json'
files=[]
def record(file,title,author,reference,rights,role,check=None):
    path=ROOT/file
    mark=digest(path)
    if check and mark!=check:raise ValueError((file,check,mark))
    files.append(dict(file=file,title=title,author=author,reference=reference,rights=rights,role=role,sha256=mark))
r=Dry().run()
print(len(r.rows),Counter(v['key'] for v in r.rows))
for q in range(3):
 n=[film.sample_count(i/film.FPS,q) for i in range(film.COUNT)]
 print(q,sum(n),round(sum(n)/len(n),3),max(n))
for f,v in [('Text',420),('Display',530),('Book',550),('Semibold',620),('Strong',720),('Heavy',860)]:
 record('../assets/'+f+'.ttf','Inter '+str(v),'Rasmus Andersson','https://rsms.me/inter/','SIL Open Font License 1.1','Vector typesetting')
record('private/logos.zip','OpenAI logo package','OpenAI','https://openai.com/brand/','OpenAI brand guidance and marks usage terms','Blossom used unchanged beside two illustrated ChatGPT responses')
cipher=json.loads((ROOT/'private/cipher.json').read_text())
record('private/cipher.mp3','Cipher','Kevin MacLeod',cipher['page'],'Creative Commons Attribution 4.0','Edited music bed, ISRC USUAN1100844',cipher['sha256'])
data=json.loads((ROOT/'private/field.json').read_text())
ui=ROOT.parent/'assets/kenney-interface'
kenney=json.loads((ui/'sources.json').read_text())
audio={}
for row in data:
 path='private/'+row['file']
 audio[row['name']]=ROOT/path
 if any(v['key']==row['name'] for v in r.rows):
  record(path,row['title'].removeprefix('Freesound - ').split(' by ')[0],row['author'],row['page'],'CC0 1.0','Processed field recording',row['sha256'])
for key in sorted({v['key'] for v in r.rows if v['key'].startswith('ui/')}):
 name=key[3:]+'.ogg'
 audio[key]=ui/name
 record('../assets/kenney-interface/'+name,name,kenney['artist'],kenney['source'],kenney['license'],kenney['pack'],kenney['files'][name])
dur={key:sf.info(path).duration for key,path in audio.items()}
for evt in r.rows:
 if not (0.<=evt['t']<film.COUNT/60. and 0<=evt['low']<=evt['point']<evt['high']<=dur[evt['key']]+.002):
  print(evt,dur[evt['key']]);raise ValueError(evt)
print(dur)
dest.write_text(json.dumps(files,indent=2,ensure_ascii=False),encoding='utf-8')
print(dest,len(files))

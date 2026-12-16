"""Build a provenance record without distributing any private source file."""
from pathlib import Path
import json,hashlib
base=Path(__file__).resolve().parents[1]
D=base/'private'
entries=[]
def record(path,title,author,page,rights,use):
    file=base/path if path.startswith('../') else D/path
    with file.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    entries.append(dict(file=(path if path.startswith('../') else 'private/'+path),title=title,author=author,reference=page,rights=rights,sha256=sha,role=use))
pd='CC0 1.0, early publication recorded on Wikimedia Commons'
record('walls.jpg','Sandstone Antelope Canyon','Sebastien Gabriel','https://commons.wikimedia.org/wiki/File:Sandstone_Antelope_Canyon_(Unsplash).jpg',pd,'Red grade, cover crop and a sample of natural stone detail')
record('light.jpg','antelope canyon','Martina Misar-Tummeltshammer','https://commons.wikimedia.org/wiki/File:Antelope_canyon_(Unsplash).jpg',pd,'Grade, crop and letter fills')
fonts='https://github.com/google/fonts/tree/main/ofl/instrumentserif'
for f,style in [('Roman','Regular'),('Italic','Italic')]:
    record(f+'.ttf','Instrument Serif '+style,'The Instrument Serif Project Authors',fonts,'SIL OFL 1.1','Story type')
record('framer.zip','Framer Essentials','Framer','https://www.framer.com/brand','Framer marks. Subject to the brand and trademark guidance.','Unmodified vector identification')
record('resonance.mp3','Resonance','Scott Buckley','https://www.scottbuckley.com.au/library/resonance/','CC BY 4.0','Two excerpts with the original ending and level changes.')
for item in json.loads((D/'field.json').read_text(encoding='utf-8')):
    record(item['file'],item['title'],item['author'],item['page'],'CC0 1.0','Excerpted foley and ambience')
    if entries[-1]['sha256']!=item['sha256']:raise ValueError('Changed recording')
for name in ['Text','Semibold','Strong']:
    record('../assets/'+name+'.ttf','Inter '+name,'Rasmus Andersson','https://rsms.me/inter/','SIL OFL 1.1','Interface and specimen type')
meta=json.loads((base.parent/'assets/kenney-interface/sources.json').read_text(encoding='utf-8'))
for name in ['click_001','select_001','switch_002','tick_001']:
    k=name+'.ogg'
    record('../assets/kenney-interface/'+k,meta['pack']+' · '+k,meta['artist'],meta['source'],meta['license'],'Editor control or galley tooth')
    if entries[-1]['sha256']!=meta['files'][k]:raise ValueError('Changed UI recording')
out=base/'sources.json'
out.write_text(json.dumps(entries,indent=2),encoding='utf-8')
print(len(entries),'verified')

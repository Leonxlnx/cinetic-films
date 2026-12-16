"""Verify the frozen public sources, without network access."""
from pathlib import Path
import sys,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def sha(file):
    with file.open('rb') as src:
        h=hashlib.sha256()
        for data in iter(lambda:src.read(1048576),b''):h.update(data)
    return h.hexdigest()
def collect():
    index=json.loads((ROOT/'refs/sources.json').read_text(encoding='utf-8'))
    active={}
    reference={}
    for key,path in [('cache/ModernJazzSamba.mp3','assets/ModernJazzSamba.mp3'),
            *[(name,name) for name in ('assets/googlesans.ttf','assets/googlesansflex.ttf',
              'assets/googlesans-OFL.txt','assets/googlesansflex-OFL.txt','refs/first-hero.png')]]:
        source=index[key]
        active[path]=dict(source=source['url'],sha256=source['sha'])
    for path in ('refs/first.html','refs/brain.m4v','refs/help.html','refs/lic.html','refs/pieces.json'):
        source=index[path]
        reference[path]=dict(source=source['url'],sha256=source['sha'])
    pack=ROOT.parent/'assets'/'kenney-interface'
    info=json.loads((pack/'sources.json').read_text(encoding='utf-8-sig'))
    for name in ('tick_002.ogg','click_001.ogg','License.txt'):
        active['../assets/kenney-interface/'+name]=dict(source=info['source'],sha256=info['files'][name])
    result=dict(local_inputs=active,
        interface_sounds=dict(collection=info['pack'],artist=info['artist'],source=info['source'],
             license='https://creativecommons.org/publicdomain/zero/1.0/',archive_sha256=info['archive'],
             uses=dict(press='tick_002.ogg',release='click_001.ogg'),
             changes='Resampled, panned and layered under the four synthesized interactions. Release follows press by 42 ms.'),
        recording=dict(title='Modern Jazz Samba',artist='Kevin MacLeod',isrc='USUAN1100153',
                       license='https://creativecommons.org/licenses/by/4.0/',
                       changes='Excerpts, timing edits, level automation and a stereo mix with new sound design.'),
        typefaces=dict(families=['Google Sans','Google Sans Flex'],license='SIL Open Font License 1.1'),
        identification=dict(owner='Google',source='refs/first-hero.png',
               crop=[387,331,914,400],rect='x0 y0 x1 y1, right and bottom exclusive',
               detail='The launch wordmark and symbol remain together in the final title. The small header uses the symbol alone.'),
        guide='NOTES.md',consulted=reference)
    return result
def verify(ledger,refs=False):
    for group in ('local_inputs','consulted') if refs else ('local_inputs',):
        for path,fields in ledger[group].items():
            if sha(ROOT/path)!=fields['sha256']:raise ValueError(path)
            print('OK',path)
if __name__=='__main__':
    source=ROOT/'materials.json'
    if '--collect' in sys.argv:
        data=collect()
        verify(data,True)
        source.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    else:
        verify(json.loads(source.read_text(encoding='utf-8')),'--all' in sys.argv)

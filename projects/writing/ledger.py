"""Trace only material that contributes to the delivered film, plus first-party reference art."""
from inputs import *
from receipt import save,jsonread
from fontTools.ttLib import TTFont
from recover import ARCHIVE,TRACK
from collections import defaultdict
import argparse,zipfile

CC0='https://creativecommons.org/publicdomain/zero/1.0/'
OFL='https://github.com/rsms/inter/blob/master/LICENSE.txt'
INTER='https://rsms.me/inter/'
APPLE='https://www.apple.com/legal/intellectual-property/guidelinesfor3rdparties.html'
NAMES={
    'mouse.mp3':('Apple Magic Mouse, Single Click','Joseph Sardin'),
    'cap.mp3':('Pen cap','Joseph Sardin'),
    'click.mp3':('Pen click','Joseph Sardin'),
    'clap.mp3':('Clapperboard','Joseph Sardin'),
    'turn.mp3':('Turned Page','DavidGreck'),
    'fold.mp3':('Newspaper page','Joseph Sardin'),
    'lead.mp3':('Pencil #2','Joseph Sardin and Axeline T.'),
    'write.mp3':('Pencil, signature #1','Joseph Sardin and Axeline T.')
}
APPLE_FILES={
    'assets/guide1':('Current Mac User Guide panel','Compared with the macOS 26 panel',False),
    'assets/guide261.png':('macOS 26 Notes and Writing Tools','Reference for control geometry and materials',False),
    'assets/guide262.png':('Writing Tools button','Supplied transparent artwork placed beside selected text',True),
    'assets/guide263.png':('Writing Tools toolbar icon','Supplied transparent artwork placed in Notes',True),
    'cache/brand.html':('Apple global navigation symbol','Rasterized the inline path, preserving its aspect ratio',True)
}
def file(p):
    return dict(local=os.path.relpath(p,ROOT).replace('\\','/'),bytes=p.stat().st_size,sha256=digest(p))
def asset(p,book):
    data=jsonread(p.with_suffix(p.suffix+'.json'))
    where=file(p)
    assert where['local']==data['path']and where['sha256']==data['sha256']and where['bytes']==data['bytes']
    assert data['source']in book,'Missing credit '+data['source']
    return dict(**where,source=data['source'],original_receipt=where['local']+'.json')
def make(key):
    credit=ROOT/'credits.md'
    book=credit.read_text('utf8')
    for s in (CC0,OFL,INTER,APPLE):assert s in book
    path=V/(key+'-cues.json')
    cues=jsonread(path)
    uses=defaultdict(list)
    for i,cue in enumerate(cues):
        uses[cue['source']].append(i)
    ui=[dict(**asset(ROOT/p,book),title=title,author='Apple Inc.',treatment=role,visible=used,terms=APPLE)
        for p,(title,role,used)in APPLE_FILES.items()]
    alphabet=[]
    for face in ['Text','Display','Semibold','Strong']:
        p=ROOT.parent/'assets'/(face+'.ttf')
        with TTFont(p)as font:
            name=font['name'].getDebugName(4)
            assert 'Inter'in name
            alphabet.append(dict(**file(p),name=name,weight=font['OS/2'].usWeightClass,source=INTER,terms=OFL,
                                 author='Rasmus Andersson and the Inter Project Authors'))
    with zipfile.ZipFile(S/'candidate.zip')as bundle:
        notes=bundle.read('Licence CC0.txt')
        assert b'creativecommons.org/publicdomain/zero/1.0/'in notes
        data=bundle.read(ARCHIVE)
        assert hashlib.sha256(data).hexdigest()==TRACK==digest(S/'lfm5.mp3')
    music=dict(**asset(S/'candidate.zip',book),title='Waiting TTTT',album='Minimal Ambient Bounce',
               author='Loyalty Freak Music (Rrrrrose)',terms=CC0,track=ARCHIVE,member=file(S/'lfm5.mp3'),
               cue_indices=uses.pop('lfm5.mp3'),dedication_sha256=hashlib.sha256(notes).hexdigest())
    assert len(music['cue_indices'])==4
    field=[]
    for name,(title,person)in NAMES.items():
        assert name in uses and title in book
        field.append(dict(**asset(S/name,book),title=title,author=person,terms=CC0,cue_indices=uses.pop(name)))
    synth=[]
    for name,ids in sorted(uses.items()):
        assert name in ('dot0.wav','dot1.wav','dot2.wav','dot3.wav','press.wav','ink.wav','triplet.wav')
        synth.append(dict(**file(S/name),algorithm='voice.py',cue_indices=ids))
    assigned=sorted([i for row in [music,*field,*synth]for i in row['cue_indices']])
    assert assigned==list(range(len(cues)))
    report=dict(credits=file(credit),cue_sheet=file(path),indexing='zero-based chronological cues',ui=ui,
                lettering=alphabet,music=music,field=field,generated=synth)
    save(V/(key+'-sources.json'),report)
    print('Checksummed',len(cues),'scheduled events,',len(field),'recordings,',len(synth),'generated sounds,',
          len(ui),'Apple assets and',len(alphabet),'font files.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='master-a')
    make(p.parse_args().key)


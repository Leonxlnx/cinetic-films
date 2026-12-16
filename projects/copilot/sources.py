"""Production inputs, grouped by the credits and stored as relative paths."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'source'
ARCHIVE=ROOT/'source-inputs.json'
CODICONS=('account arrow-down check chevron-down chevron-right close collapse-all comment '
          'debug-alt ellipsis extensions files keyboard-tab play python search settings-gear '
          'source-control split-horizontal symbol-namespace').split()
FONT='MonaSansVF[wdth,opsz,wght].ttf'
REFERENCES={
    'mona':dict(title='Mona Sans variable 2.0.27',creator='The Mona Sans Project Authors',
        page='https://github.com/github/mona-sans/releases/tag/v2.0.27',
        source='https://github.com/github/mona-sans/releases/download/v2.0.27/mona-sans-variable-v2.0.27.zip',
        license='https://openfontlicense.org/open-font-license-official-text/',changes='Optical instances and pair spacing.'),
    'codicons':dict(title='Codicons for Visual Studio Code',creator='Microsoft',
        page='https://github.com/microsoft/vscode-codicons',
        source='https://registry.npmjs.org/@vscode/codicons/-/codicons-0.0.46-24.tgz',
        license='https://creativecommons.org/licenses/by/4.0/',
        changes='Scale and color changes. The engraved Tab is a distance field based on its silhouette.'),
    'paper':dict(title='10 Book Page Flips',creator='StarNinjas',
        page='https://opengameart.org/content/10-book-page-flips',
        source='https://opengameart.org/sites/default/files/book_flips_-_starninjas.zip'),
    'map':dict(title='Opening and Closing a Map Sounds',creator='Julie Damsgaard/Spring Spring/Spring Enterprises',
        page='https://opengameart.org/content/opening-and-closing-a-map-sounds',
        source='https://opengameart.org/sites/default/files/snd_close_map.wav'),
    'keys':dict(title='Keyboard Soundpack #1 [Typing and Single Keystrokes]',creator='unicaegames',
        page='https://opengameart.org/content/keyboard-soundpack-1-typing-and-single-keystrokes',
        source='https://opengameart.org/sites/default/files/unicae_games_keyboard_soundpack_1_0.zip'),
    'interface':dict(title='Interface Sounds',creator='Kenney',page='https://opengameart.org/content/interface-sounds'),
    'music':dict(title='Wallpaper',creator='Kevin MacLeod',isrc='USUAN1100843',
        page='https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1100843',
        license='https://creativecommons.org/licenses/by/4.0/',
        changes='Excerpt, fades, stereo mix and synchronization to the film.'),
}
for key in ('paper','map','keys','interface'):
    REFERENCES[key].update(license='https://creativecommons.org/publicdomain/zero/1.0/',
                            changes='Trim, filtering, speed, stereo placement and layering.')
def digest(file):
    with open(file,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def source_files(cues):
    groups={'mona':[SRC/FONT],'codicons':[SRC/'codicons'/(s+'.svg') for s in CODICONS]}
    for key in sorted({q['source'] for q in cues}):
        if key=='Wallpaper.mp3':group='music'
        elif key.startswith('book_flip.'):group='paper'
        elif key.startswith('snd_close_map.'):group='map'
        elif key.startswith('keypress-'):group='keys'
        elif '.' not in key:group='interface'
        else:raise KeyError(key)
        local=ROOT.parent/'assets/kenney-interface'/(key+'.ogg') if group=='interface' else SRC/key
        groups.setdefault(group,[]).append(local)
    return groups
def write(cues):
    data={}
    for key,files in source_files(cues).items():
        paths=[dict(path=file.relative_to(ROOT.parent).as_posix(),sha256=digest(file),size=file.stat().st_size)
               for file in files]
        data[key]=dict(**REFERENCES[key],files=paths)
    ARCHIVE.write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
    return data
def verify():
    receipt=json.loads(ARCHIVE.read_text('utf8'))
    mismatches=[]
    for group in receipt.values():
        for item in group['files']:
            location=(ROOT.parent/item['path']).resolve()
            if not location.is_relative_to(ROOT.parent):raise ValueError(item['path'])
            if not location.is_file():mismatches.append(('missing',item['path']))
            elif digest(location)!=item['sha256']:mismatches.append(('different',item['path']))
    if mismatches:
        raise ValueError('Check against source-inputs.json.\n'+'\n'.join(' '.join(t) for t in mismatches))
    return sum(len(group['files']) for group in receipt.values())

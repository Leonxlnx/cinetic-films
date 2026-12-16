"""Source receipts for the CC0 recordings used for contact design."""
from source import *
PAGES={
 'clicks':'https://freesound.org/people/5ro4/sounds/609533/',
 'key3':'https://freesound.org/people/StavSounds/sounds/766633/',
 'key9':'https://freesound.org/people/StavSounds/sounds/766640/',
 'submerge':'https://freesound.org/people/KolbyRFX/sounds/852167/',
 'drops':'https://freesound.org/people/felix.blume/sounds/384218/',
 'bubbles':'https://freesound.org/people/thaighaudio/sounds/349883/'
}
def originals():
    for key,url in PAGES.items():
        p=page(url,key)
        assert any('creativecommons.org/publicdomain/zero/1.0/' in e['href'] for e in p.find_all('a',href=True))
        audio=p.select_one('[data-static-file-url]')['data-static-file-url']
        assert audio.startswith('https://cdn.freesound.org/previews/') and audio.endswith('-hq.mp3')
        grab(audio,'sounds/'+key+'.mp3')
if __name__=='__main__':originals()


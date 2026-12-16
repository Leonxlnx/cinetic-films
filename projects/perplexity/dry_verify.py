"""Static-only pipeline checks, without creating media."""
from machine import *
from pathlib import Path
import ast,json
for name in 'studio frame lens rim paper ui opening answer wetprint computer study return_to_subject finale spray film build media monitor listen_back guide verify soundtrack arrange'.split():
    ast.parse((P/(name+'.py')).read_text(encoding='utf-8-sig'))
print('All source trees parsed',flush=True)
import media,build,film,verify
for e in build.PLANS.values():
    a,b=e.edges[:2]
    print(e.key,build.picture_signature(e,a,b)['source'])
print(media.digest(build.MUSIC_FILES))
from importlib.metadata import version
for k in 'numpy scipy soundfile pyloudnorm Pillow moderngl skia-python uharfbuzz fonttools psutil requests beautifulsoup4'.split():
    print(k,version(k))
print('cv2',film.cv2.__version__)

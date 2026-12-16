"""Describe the offline source set actually used in production."""
from pathlib import Path
import json,sys,importlib.metadata as metadata
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle
gentle()
REFERENCE={
    'sun.jpg':'Kuhn · Matterhorn · 4 May 2016 · Wikimedia Commons original 23979169808',
    'blue.jpg':'Kuhn · Matterhorn, Switzerland · 13 July 2019 · Wikimedia Commons original 48833867251',
    'brand.svg':'Adobe Lightroom app mark',
    'snow.tif':'Copernicus DEM GLO-30 · Copernicus_DSM_COG_10_N45_00_E007_00_DEM.tif',
    'air.hdr':'Poly Haven · Kloofendal 38d Partly Cloudy, Pure Sky · HDR 4096 by 2048',
    'SourceSans3-Black.otf':'Adobe Source Sans 3 · Black',
    'SourceSans3-Regular.otf':'Adobe Source Sans 3 · Regular',
    'SourceSans3-Semibold.otf':'Adobe Source Sans 3 · Semibold',
    'SourceSerif4-It.otf':'Adobe Source Serif 4 · Italic',
    'SourceSerif4Display-It.otf':'Adobe Source Serif 4 Display · Italic',
    'EscapeVelocity.mp3':'Scott Buckley · Escape Velocity',
    'photo.ogg':'themightyglider · Camera',
    'park_ambience_river.wav':'Thimras · Park ambiences · River',
    'park_ambience_wind.wav':'Thimras · Park ambiences · Wind',
    'splash1_0.wav':'Peludo · Water Splash and sand footsteps · Splash 1',
    'splash2_0.wav':'Peludo · Water Splash and sand footsteps · Splash 2',
}
PACKAGES='numpy scipy Pillow opencv-python skia-python uharfbuzz moderngl glcontext soundfile psutil'.split()
def make():
    receipt=json.loads((ROOT/'parts/master-a/state.json').read_text('utf8'))
    assets=receipt['render']['assets']
    effects={Path(name).name:'Kenney · Interface Sounds 1.0' for name in assets if name.startswith('assets/kenney-interface/')}
    names={**REFERENCE,**effects}
    items=[]
    for file,title in names.items():
        name=('assets/kenney-interface/' if file in effects else 'lightroom/source/')+file
        path=ROOT.parent/name
        items.append(dict(path=name,title=title,bytes=path.stat().st_size,sha256=assets[name]))
    data=dict(root='projects/',credits='lightroom/credits.md',inputs=items,python=sys.version.split()[0])
    (ROOT/'source-inputs.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
    packages=list(PACKAGES)
    if not any(d.name=='opencv-python' for d in metadata.distributions()):
        packages[packages.index('opencv-python')]='opencv-python-headless'
    dependencies=[k+'=='+metadata.version(k) for k in packages]
    (ROOT/'requirements.txt').write_text('\n'.join(dependencies)+'\n','utf8')
    print(len(items),'mandatory inputs,',dependencies,flush=True)
if __name__=='__main__':make()

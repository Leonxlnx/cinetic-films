import sys
from pathlib import Path
sys.path.insert(0,'projects')
import guard
guard.gentle()
from PIL import Image, ImageDraw
air=Path(__file__).resolve().parents[1]
vfx=Path('work/vfx-read')
watch=[vfx/f'{x:02}.jpg' for x in [9,12,21,22,23,24,26,34,36,37,39]]
reject=[Path('delivery/Review')/x/'overview.png' for x in ['gemini','mindmap','study','copilot','codex']]
for i,src in enumerate([reject,watch]):
    m=Image.new('RGB',(1400,((len(src)+1)//2)*400),'#25272C')
    for j,f in enumerate(src):
        im=Image.open(f)
        im.thumbnail((680,370))
        p=(j%2*700,j//2*400+18)
        m.paste(im,p)
        ImageDraw.Draw(m).text((p[0],p[1]-18),f.stem if i else f.parent.name,'white')
    m.save(air/f'ref/read{i}.jpg',quality=84)

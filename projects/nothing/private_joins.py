"""Local-only review of the viewer-supplied references. Not part of release."""
from common import *
import json,subprocess
folder=D.parents[1]/'work'/'nine'
sys.path.insert(0,str(folder))
import detail
cases={'1':[(183,210),(1584,1602)],'3':[(125,149),(488,512)],'6':[(122,146),(346,364)],'9':[(125,143),(563,587)]}
sources=json.loads((folder/'sources.json').read_text(encoding='utf8'))
for name,windows in cases.items():
    guard.budget(D,10)
    detail.sheet(name, windows,width=192,cols=6,target=R/f'detail{name}.jpg')
    src=sources[int(name)-1]['path']
    subprocess.run(['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','1','-i',src,'-map','0:a:0','-vn','-ar','16000','-ac','1','-y',str(R/f'ref{name}.wav')],check=True)
    view=detail.view(name)
    print(name,len(view['data']),view['info']['fps'])
    for a,b in windows:
        start=view['data'][a][1]
        end=view['data'][b][1]
        print(start,end,[o['t'] for o in sorted((o for o in view['onsets'] if start-.04<=o['t']<=end+.05),key=lambda x:-x['strength'])[:4]])

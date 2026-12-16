"""Build the used-source manifest from the existing local records. No requests."""
from optics import ROOT,guard
import flights,conform,json
from select_day import ORDER
from PIL import Image
import soundfile as sf

def info(p):
    return {'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':conform.digest(p)}

def record():
    guard.budget(ROOT)
    data={'title':'First light','photography':[],'sound':[],'ui':[]}
    credits=(ROOT/'credits.md').read_text('utf-8')
    sources=flights.read_sources()
    prev=''
    for k in ORDER:
        item=sources[k]
        path=ROOT/'assets'/f'{k:03}.jpg'
        with Image.open(path) as im:
            stamp=im.getexif().get(306,'')
            assert stamp>prev
            prev=stamp
            entry={'id':k,'width':im.width,'height':im.height,'exif_time':stamp}
        assert item['photographer']=='Sonse' and item['license']=='CC BY 2.0'
        assert item['url'] in credits
        data['photography'].append({**entry,**item,**info(path)})
    for name in ['0011.wav','1428.wav','2818.wav','778358.mp3','liqwyd-so-good.mp3']:
        path=ROOT/'audio'/name
        sidecar=json.loads(path.with_suffix('.json').read_text('utf-8'))
        assert conform.digest(path)==sidecar['sha256']
        with sf.SoundFile(path) as file:
            entry={'samples':file.frames,'rate':file.samplerate,'channels':file.channels}
        data['sound'].append({**entry,**sidecar,**info(path)})
    for name,url in json.loads((ROOT/'ui_sources.json').read_text('utf-8')).items():
        data['ui'].append({'source':url,**info(ROOT/name)})
    conform.dump(ROOT/'source-manifest.json',data)
    print('Recorded',len(data['photography']),'photos and',len(data['sound']),'recordings')
    return data

if __name__=='__main__':record()


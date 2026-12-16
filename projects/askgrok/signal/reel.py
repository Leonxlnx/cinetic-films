"""Pack a self-contained, live local instrument. No video, server, or telemetry."""
from studio import *
import struct,base64,zlib,hashlib
from machine import shader,vert
import soundfile as sf
from html import escape
O=ROOT/'Vorschau'
O.mkdir(exist_ok=True)
def blob(b):
    return base64.b64encode(zlib.compress(b,3)).decode('ascii')
def texture_data(name):
    if name.startswith('!'):return blob((A/(name[1:]+'.flt')).read_bytes())
    if name.startswith('@'):
        pic=source(A/(name[1:]+'.png'))
        return blob(struct.pack('<III',pic.width(),pic.height(),4)+pix(pic).tobytes())
    return blob((A/(name+'.tex')).read_bytes())
def pack(where,audio,span):
    wave=Path(audio).read_bytes()
    assert sf.info(audio).frames>=span*800
    shaders={n:shader(n) for n in ('library','iris','develop','soft','portraits','aurore','desk','pulse')}
    shaders['tri']=vert.split('\n',1)[1]
    shaders['cast']=(P/'cast.vert').read_text('utf8')
    data={'programs':shaders,'textures':{k:texture_data(k) for k in ('salt','crest','words','faces','palette','!sweep','!typebeat','desktop','icons')},
          'sound':blob(wave),'frames':span}
    html=(P/'stage.html').read_text('utf8').replace('/*DATA*/null',json.dumps(data,ensure_ascii=True,separators=(',',':'))).replace('/*REEL*/',(P/'stage.js').read_text('utf8')).replace('@@SPAN@@',('%.2f'%(span/60)).replace('.',','))
    path=Path(where);file=path.with_suffix('.inprogress')
    file.write_text(html,encoding='utf-8',newline='\n')
    print(path,round(file.stat().st_size/1e6,2),'MB')
    file.replace(path)
if __name__=='__main__':
    pack(O/('Grok-Bot.html' if 'show' in sys.argv else 'Grok-Bot-Auftrag.html'),D/'opening-mix.wav',450)

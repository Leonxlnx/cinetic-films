"""One-frame 4:2:0 chroma test using the native f431 witness."""
from pathlib import Path
import sys,subprocess as sp,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
import numpy as np
from PIL import Image,ImageDraw

ROOT=HERE/'audit-master-a'
W=370;H=188
def execute(args,raw=None):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2',*args]
    return sp.run(cmd,input=raw,stdout=sp.PIPE,check=True).stdout
def stamp(im):
    x=754+3;y=216+2
    return np.asarray(im.convert('RGB'))[y+1:y+1+H,x+1:x+1+W].copy()
def encode(rgb,flags='bicubic',siting='',quality=None):
    vf='scale=out_color_matrix=bt709:out_range=tv:flags='+flags+siting+',format=yuv420p'
    args=['-f','rawvideo','-s',f'{W}x{H}','-pix_fmt','rgb24','-i','pipe:0','-vf',vf]
    if quality is None:return execute(args+['-threads','2','-f','rawvideo','pipe:1'],rgb.tobytes())
    avc=execute(args+['-c:v','libx264','-preset','fast','-threads','2','-crf',str(quality),'-f','h264','pipe:1'],rgb.tobytes())
    return execute(['-i','pipe:0','-threads','2','-f','rawvideo','-pix_fmt','yuv420p','pipe:1'],avc)
def decode(raw,flags='lanczos',siting=''):
    vf='scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags='+flags+siting+',format=rgb24'
    data=execute(['-f','rawvideo','-s',f'{W}x{H}','-pix_fmt','yuv420p','-i','pipe:0','-vf',vf,
                  '-threads','2','-f','rawvideo','pipe:1'],raw)
    return np.frombuffer(data,np.uint8).reshape((H,W,3))
def note(x):return x[121:181,204:264]
def run():
    work=HERE/'chroma';work.mkdir(exist_ok=True)
    raw=execute(['-ss',str(431./60.),'-i',str(HERE/'master-a.mp4'),'-an','-frames:v','1',
                 '-vf',f'crop={W}:{H}:738:372:exact=1','-threads','2','-f','rawvideo','-pix_fmt','yuv420p','pipe:1'])
    original=stamp(Image.open(ROOT/'native-1.png'))
    encoded=encode(original)
    views=[]
    high='lanczos+full_chroma_int+accurate_rnd'
    views.append(('Before 420',original))
    views.append(('Master A',decode(raw)))
    views.append(('A   /   interpolated',decode(raw,high)))
    views.append(('A   /   centered',decode(raw,high,':in_chroma_loc=center')))
    views.append(('Uncompressed 420',decode(encoded)))
    views.append(('420   /   interpolated',decode(encoded,high)))
    for title,flags,siting in [
         ('Bicubic','bicubic+full_chroma_inp+accurate_rnd',''),
         ('Sinc','lanczos+full_chroma_inp+accurate_rnd',''),
         ('Sinc left','lanczos+full_chroma_inp+accurate_rnd',':out_chroma_loc=left'),
         ('Sinc centered','lanczos+full_chroma_inp+accurate_rnd',':out_chroma_loc=center')]:
        yuv=encode(original,flags,siting)
        views.append((title,decode(yuv)))
        views.append((title+'   /   interpolated',decode(yuv,high)))
    for q in (14,11,8):
        yuv=encode(original,quality=q)
        views.append((f'CRF {q}   /   I frame',decode(yuv)))
        views.append((f'CRF {q}   /   interpolated',decode(yuv,high)))
    stats=[]
    board=Image.new('RGB',(1016,268*((len(views)+3)//4)),(11,12,16));pen=ImageDraw.Draw(board)
    for i,(tag,rgb) in enumerate(views):
        chip=note(rgb)
        err=chip.astype('f4')-note(original)
        rmse=round(float(np.sqrt(np.mean(err*err))),2)
        mae=round(float(abs(err).mean()),2)
        stats.append(dict(test=tag,rmse=rmse,mae=mae))
        x=6+i%4*254;y=6+i//4*268
        board.paste(Image.fromarray(chip).resize((234,234),Image.Resampling.NEAREST),(x,y))
        pen.text((x+1,y+236),f'{tag}   {rmse}',fill=(208,218,226))
        print(tag,rmse,mae,flush=True)
    board.save(work/'icon.png',compress_level=2)
    (work/'icon.json').write_text(json.dumps(stats,indent=2),'utf8')
if __name__=='__main__':run()

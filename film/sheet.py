"""Make a compact beat sheet from frames of the encoded film."""
from pathlib import Path
import cv2 as cv
import numpy as np
import subprocess as sp
import argparse
from art import txt, sk, color, W, rr

BEATS = [
 (18,'First light'), (76,'The premise'), (143,'The question'),
 (326,'The request'), (404,'The setting'), (484,'Switch on'),
 (608,'Persistent mode'), (809,'Work begins'), (895,'Time passes'),
 (996,'Assembly'), (1189,'A failed check'), (1336,'The fix'),
 (1480,'Both checks pass'), (1609,'Atlas'), (1703,'After dark'),
 (1830,'City lights'), (2079,'The return'), (2332,'Codex')
]


def build(movie, out):
    w, h = 864,486
    pad, gutter = 86, 28
    width, height = pad*2+3*w+gutter*2, 214+((len(BEATS)+2)//3)*(h+92)+26
    data = np.zeros((height,width,4),np.uint8)
    info = sk.ImageInfo.Make(width,height,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    surface = sk.Surface.MakeRasterDirect(info,data,width*4)
    c = surface.getCanvas()
    c.clear(color(0xf4f5f7))
    txt(c,'Give it time',pad-2,111,85,0x151619,'Medium',-.041,0)
    txt(c,'Persistent mode in Codex',width-pad,96,39,0x16181e,'Medium',-.027,1)
    txt(c,'40 seconds  /  60 fps',width-pad,142,29,0x60656c,'Regular',-.012,1)
    select = '+'.join(f'eq(n\\,{i})' for i,_ in BEATS)
    cmd = ['ffmpeg','-hide_banner','-v','error','-i',str(movie),'-map','0:v:0','-an',
           '-vf',f'select={select},scale={w}:{h}:in_color_matrix=bt709:flags=lanczos+accurate_rnd',
           '-fps_mode','passthrough','-pix_fmt','bgra','-f','rawvideo','-']
    pipe = sp.Popen(cmd,stdout=sp.PIPE)
    for i,(frame,caption) in enumerate(BEATS):
        x,y = pad+(w+gutter)*(i%3), 214+(h+92)*(i//3)
        px=pipe.stdout.read(w*h*4)
        if len(px)!=w*h*4:
            raise ValueError(f'Cannot extract frame {frame}')
        data[y:y+h,x:x+w]=np.frombuffer(px,dtype=np.uint8).reshape((h,w,4))
        rr(c,x,y,w,h,0,0x202530,.09,stroke=2)
        txt(c,caption,x,y+h+38,30,0x1b1c21,'Medium',-.017,0)
        txt(c,f'{frame/60:05.2f} s',x+w,y+h+37,28,0x666c74,'Mono',-.02,1)
    if pipe.wait()!=0:
        raise ValueError('Extract failed')
    out.parent.mkdir(exist_ok=True,parents=True)
    if not cv.imwrite(str(out),data[:,:,:3],[cv.IMWRITE_JPEG_QUALITY,96]):
        raise ValueError('Sheet write failed')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('movie',type=Path)
    p.add_argument('-o',type=Path,default=Path('delivery/Storyboard.jpg'))
    args=p.parse_args()
    build(args.movie,args.o)

"""Extract a concise camera proof at exact moments of the decoded cut."""
from common import *
import subprocess as sp
import json
from argparse import ArgumentParser
from fractions import Fraction

MOMENTS=[
    (.7,'Opening texture'),(2.07,'Baseline'),(6.39,'Selection'),
    (8.64,'Editor'),(11.82,'Prototype'),(16.95,'Draw connection'),
    (20.81,'Two posters'),(24.68,'Destination'),(29.36,'Transition'),
    (34.43,'Duration'),(37.79,'Present'),(40.97,'Serve'),
    (42.68,'Matching layers'),(43.99,'Ace'),(50.23,'Centre net'),
    (54.08,'Line call'),(57.78,'Game'),(65.54,'Match'),
    (68.41,'Reveal'),(71.59,'Cursor racquet'),(72.39,'Return volley'),
    (81.25,'Two frames'),(84.56,'One rally'),(91.08,'Identity')]

def rate(video):
    raw=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                         'stream=r_frame_rate','-of','json',str(video)])
    return float(Fraction(json.loads(raw)['streams'][0]['r_frame_rate']))

def frames(video,numbers,width):
    """Decode selected frames through the same color matrix as the encode."""
    numbers=sorted(set(numbers))
    height=width*9//16
    test='+'.join(f'eq(n,{i})' for i in numbers)
    graph=(f"select='{test}',scale={width}:{height}:flags=lanczos:"
           'in_range=tv:in_color_matrix=bt709:out_range=pc,format=rgb24')
    cmd=['ffmpeg','-v','error','-threads','2','-i',str(video),'-an','-sn',
         '-filter_threads','1','-vf',graph,'-fps_mode','passthrough',
         '-frames:v',str(len(numbers)),'-threads','1','-f','rawvideo','pipe:1']
    with sp.Popen(cmd,stdout=sp.PIPE) as p:
        try:
            for f in numbers:
                guard.budget(ROOT)
                data=p.stdout.read(width*height*3)
                if len(data)!=width*height*3:raise IOError(f'Frame {f} not found in {video}.')
                yield f,np.frombuffer(data,np.uint8).reshape((height,width,3))
        finally:
            p.stdout.close()
        if p.wait():raise IOError('Frame extraction failed.')

def hero(video,out,beat):
    for f,rgb in frames(video,[round(beat*B*rate(video))],1920):
        sk.Image.fromarray(cv.cvtColor(rgb,cv.COLOR_RGB2RGBA),colorType=sk.kRGBA_8888_ColorType).save(str(out),sk.kJPEG,97)
        print(f'{out} from frame {f}',flush=True)

def board(video,out,width=512,items=MOMENTS):
    fps=rate(video)
    height=width*9//16
    step=width+28;row=height+72
    info=sk.ImageInfo.Make(3*step+28,110+((len(items)+2)//3)*row,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    surface=sk.Surface.MakeRaster(info)
    c=surface.getCanvas()
    c.clear(color(0xF5F5F5))
    txt(c,'Open Court',27,51,43,TEXT,'Heavy',-.06,0.)
    txt(c,'Smart animate in Figma Design',step*3,50,24,TEXT,'Text',-.025,1.)
    wanted={round(b*B*fps):(i,b,name) for i,(b,name) in enumerate(items)}
    for j,tile in frames(video,wanted,width):
        idx,b,name=wanted[j]
        arr=cv.cvtColor(tile,cv.COLOR_RGB2RGBA)
        image=sk.Image.fromarray(arr,colorType=sk.kRGBA_8888_ColorType)
        x=28+step*(idx%3);y=100+row*(idx//3)
        c.drawImage(image,x,y)
        txt(c,name,x,y+height+28,22,TEXT,'Semibold',-.015,0.)
        txt(c,f'{j/fps:.2f} s',x+width,y+height+28,20,SUB,'Text',-.01,1.)
    surface.makeImageSnapshot().save(str(out),sk.kJPEG,93)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('video',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--hero',type=float,help='Save one native frame from the 1080p movie at this beat.')
    a=p.parse_args()
    if a.hero is not None:hero(a.video,a.out,a.hero)
    else:board(a.video,a.out)

"""Landscape cover art using the film's 3D camera, shaders and real signature.

The off-axis shift here is applied to camera projection before rasterization.
Products, street, glass and line work are rendered from the production scene.
"""
from pathlib import Path
import sys,argparse,hashlib,json
from contextlib import contextmanager
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
from PIL import Image
import core,scoreglass,light,boulevard
from cut import Film
from poster import contact

# frame, camera magnification, x, y, signature center, letter size
COMPS={
    'A  Stereo':(1814,.92,0,-174,960,891,161),
    'B  On the avenue':(337,.853,0,166,960,149,156),
    'C  Stereo wide':(1814,.825,485,-31,478,753,116),
    'D  On the avenue wide':(337,.84,463,-7,479,486,116),
    'E  Microphone':(36,1.19,720,135,529,286,136),
    'F  Charge':(2218,1.03,452,-7,498,491,121),
    'G  Stereo':(1814,.873,0,-139,960,892,153),
    'H  On the avenue':(329,.896,0,159,960,160,151),
    'I  Stereo wide':(1810,.772,384,26,451,258,109),
    'J  Microphone':(71,1.12,463,251,549,253,135),
    'K  Charge':(2220,.886,407,-23,484,524,117),
    'L  Unplugged':(843,1.16,12,22,537,517,130),
}
@contextmanager
def camera(scale,dx,dy,frame):
    views={o:o.project for o in (core,scoreglass,light,boulevard)}
    def adjusted(height,distance,*args):
        p=views[core](height,distance,*args)
        p[:2]*=scale
        p[0]+=p[3]*(dx/960.)
        p[1]-=p[3]*(dy/540.)
        return p
    try:
        for module in views:module.project=adjusted
        if frame==329:
            def avenue(h,d):
                p=views[core](h,d)
                p[:2]*=1.2
                p[1]-=p[3]*.28
                return p
            boulevard.project=avenue
        if frame==1810:
            def refrain(h,d):
                p=views[core](h,d)
                p[:2]*=.954
                p[0]+=p[3]*.26
                p[1]-=p[3]*.257
                return p
            scoreglass.project=light.project=refrain
        yield
    finally:
        for module,value in views.items():module.project=value

def render(film,configuration):
    f,zoom,x,y,tx,ty,sz=configuration
    with camera(zoom,x,y,f):
        kw=film.expose(f/60.)
        film.words.queue.clear()
        film.words.show('@AirPods Pro 3',tx,ty,sz,1.,'Semibold',-.048)
        color=film.lens.end(**kw)
    return Image.fromarray(color)

def proofs(folder,index):
    film=Film(576,4)
    images=[]
    for title,parameters in list(COMPS.items())[index*6:index*6+6]:
        budget(HERE)
        sample=render(film,parameters)
        images.append((title,sample))
    contact(images,folder/('covers.jpg' if index==0 else f'covers-{index+1}.jpg'),2,width=544)

def finished(folder,code,width):
    from masterplan import inputs
    key=next(k for k in COMPS if k[:1]==code)
    film=Film(width,4)
    img=render(film,COMPS[key])
    if width>1920:img=img.resize((1920,1080),Image.Resampling.LANCZOS)
    path=folder/('cover-'+code+'.jpg')
    img.save(path,quality=97,subsampling=0,optimize=True)
    with Image.open(path) as test:assert test.size==(1920,1080)
    identity=dict(title=key,settings=COMPS[key],width=width,production=inputs()[0]['hash'],
                  file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (folder/('cover-'+code+'.json')).write_text(json.dumps(identity,indent=2),'utf8')
    print(identity,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--choose')
    p.add_argument('--batch',type=int,default=1)
    p.add_argument('--width',type=int,default=2560)
    a=p.parse_args()
    folder=HERE/'art'
    folder.mkdir(exist_ok=True)
    if a.choose:finished(folder,a.choose,a.width)
    else:proofs(folder,a.batch-1)

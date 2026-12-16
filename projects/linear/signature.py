"""Final cue. An unmodified local product mark on its exact white ground."""
from inkline import *
import hashlib
APP=P.parents[1]/'film'/'assets'/'codex.png'
SHA='ea0e54684318f0a2b6a25ff8feaaeb55b791ec00eee4a851352f175667a7d2bd'
LOCK=2592
MARK_SIZE=292
SHEET='FFFFFF'
HARBOR_BLUE='0A3352'
HARBOR_SUN='FC603B'
HARBOR_SEA='198EAC'
@cache
def codex_icon():
    raw=APP.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHA:raise RuntimeError('A verified official Codex asset is required')
    # Own decoded pixels explicitly. A lazy decoder may outlive a temporary Python byte string.
    from PIL import Image
    import io
    rgba=np.asarray(Image.open(io.BytesIO(raw)).convert('RGBA'))
    assert rgba.shape==(368,368,4) and rgba[:,:,3].min()==255 and rgba[184,184,2]>215
    return sk.Image.fromarray(rgba,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kOpaque_AlphaType,copy=True)
def icon(c,x,y,width):
    im=codex_icon()
    c.drawImageRect(im,R(x-width*.5,y-width*.5,width,width),sk.SamplingOptions(sk.CubicResampler.Mitchell()))
def crest(c,x,y,width,ink=HARBOR_BLUE,sun=HARBOR_SUN,sea=HARBOR_SEA):
    """Original Harbor identity. Two piers form the H above a channel and a setting sun."""
    with save(c,x,y,width/200):
        body=poly([(-100,55),(-100,-75),(-100,-94,-81,-94),(-54,-94),(-54,-19),
            (54,-19),(54,-94),(81,-94),(100,-94,100,-75),(100,54),
            (86,40,67,39,45,43),(30,12,-30,12,-45,43),(-67,53,-80,66,-100,55)],True)
        path(c,body,ink)
        circ(c,0,-61,33,sun)
        water=poly([(-100,69),(-78,83,-50,60,-28,59),(1,56,8,69,32,63),
                  (59,55,80,48,100,69),(100,94),(76,77,64,78,40,85),
                  (11,95,-7,79,-24,82),(-55,85,-73,102,-100,89)],True)
        path(c,water,sea)
def signature(c,public=False):
    c.clear(col(SHEET))
    if public:crest(c,960,540,218)
    else:icon(c,960,540,MARK_SIZE)
def datum():
    r=MARK_SIZE/368
    return tuple((960+(x-184)*r,540+(y-184)*r) for x,y in ((123.4,147.85),(144.3,185.65),(123.4,222.05),(193.35,222.05),(244.14,222.05)))
if __name__=='__main__':
    guard.budget(P,10)
    print(datum())
    still(signature,'codex-end')
    from PIL import Image
    im=Image.open(P/'proof'/'codex-end.png')
    assert im.getpixel((960,540))[3]==255 and im.getpixel((960,540))[2]>215
    im.crop((714,350,1206,730)).save(P/'proof'/'verified-mark.png')


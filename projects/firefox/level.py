"""Compare registration within each pane in uncompressed control crops."""
from registration import *
from PIL import Image,ImageDraw
from camera import source_frame,DIR
from contextlib import contextmanager
SHIFT=(pair.TRIM_X,pair.TRIM_Y)
STOP=2050
@contextmanager
def original_crop():
    prior=pair.focus_in
    def revised(m):
        (x,y),mag=prior(m)
        s=max(m/W,pair.VH/H)*mag
        return (x+SHIFT[0]/(W*s-m),y+SHIFT[1]/(H*s-pair.VH)),mag
    try:
        pair.focus_in=revised
        yield
    finally:
        pair.focus_in=prior
def crop(x,y):
    width,height=452,278
    l=x-width//2;t=y-height//2
    surf,c=canvas(width,height)
    c.translate(-l,-t)
    pair.confirming(c,STOP)
    rgba=np.asarray(surf.makeImageSnapshot())
    rgb=cv2.cvtColor(rgba,cv2.COLOR_BGRA2RGB)
    peak,n=warm_pixels(rgb,(100,54,width-98,height-82))
    center=[round(peak[0]+l,2),round(peak[1]+t,2)]
    return Image.fromarray(rgb),center
def study():
    with original_crop():left,a=crop(529,400)
    right,b=crop(1460,400)
    revised,c=crop(529,400)
    original=Image.new('RGB',(912,628),'#292632')
    original.paste(left,(0,0));original.paste(right,(460,0))
    original.paste(revised,(0,316));original.paste(right,(460,316))
    text=ImageDraw.Draw(original)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',16)
    d=projected(pair.paired,STOP,(pair.RIGHT,0))[0]-projected(pair.paired,STOP,(pair.LEFT,0))[0]
    for i,peak in enumerate((a,c)):
        dx=peak[0]+d-b[0]
        dy=peak[1]-b[1]
        print('warm centres',peak,b,'delta',round(dx,2),round(dy,2))
        text.text((10,284+i*316),f'{["Current","Trial"][i]}    {dx:+.2f}, {dy:+.2f} px   ·   relative to the illustrated pane',fill='#FFFBFE',font=font)
    original.save(ROOT/'style'/'pair-axes.png',compress_level=3)
def drift():
    guard.budget(ROOT,10)
    _,b=crop(1460,400)
    target=projected(pair.paired,STOP,(pair.RIGHT+pair.SPLIT_W/2,pair.TOP))
    z=pair.paired(STOP)[2]
    bx=(b[0]-target[0])/z
    by=(b[1]-target[1])/z
    rows=[]
    for f in range(1883,1938):
        n=source_frame(f)
        im=cv2.imread(str(DIR/f'{n:04d}.jpg'))
        (u,v),num=warm_pixels(im[:,:,::-1],(500,100,960,495))
        m=pair.SPLIT_W
        (x,y),mag=pair.focus_in(m)
        s=max(m/W,pair.VH/H)*mag
        dx=u*s+(m-W*s)*x-m/2-bx
        dy=v*s+(pair.VH-H*s)*y-by
        z=pair.paired(f)[2]
        rows.append(dict(frame=f,source=n,dxy=[round(dx*z,3),round(dy*z,3)]))
    report=dict(method='Projection of warm source pixels against the illustrated pane at the paired wide scale, in native pixels. The camera leaves these points at frame 1927 to see the Pause control.',frames=rows)
    (ROOT/'style'/'floating.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    for axis in (0,1):
        values=[x['dxy'][axis] for x in rows]
        print('xy'[axis],min(values),max(values),'at Pause',values[-1],flush=True)
if __name__=='__main__':
    if '--trace' in sys.argv:drift()
    else:study()

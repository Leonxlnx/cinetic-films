"""Cover photographs made with the same summit geometry, light and route."""
from alps import Alps,Camera,np,cv,budget,ROOT
from art import logo,g,txt,width,W,O
from crest import dry
from inspection import V,save,bar
from sequence import overSurface,rgba,BEAT
from dataclasses import replace
from PIL import Image
import argparse
COVERS=[
    (81.78,None,None,None),
    (82.57,None,None,None),
    (83.68,None,None,None),
    (82.57,(-988.,-411.,2996.),(-589.,-135.,2897.),57.),
    (82.57,(-1060.,-420.,3090.),(-562.,-100.,2995.),58.),
    (82.57,(-1130.,-447.,3145.),(-563.,-60.,3000.),62.),
    (81.82,(-970.,-455.,3065.),(-568.,-107.,2978.),63.),
    (82.57,(-1224.,-463.,3182.),(-523.,28.,3033.),61.),
    (82.57,(-1350.,-504.,3207.),(-513.,52.,3055.),57.),
    (81.50,None,None,None),
    (81.625,None,None,None),
    (81.92,None,None,None),
    (82.41,None,None,None),
    (82.85,None,None,None),
]
def camera(j,e):
    b,eye,target,fov=COVERS[j]
    cam=e.camera(b)
    if eye is not None:
        cam=replace(cam,eye=eye,target=target,vfov=fov,bank=-.8)
    cam.grid_anchor=(-402.,-113.,1060.)
    cam.frame_crop=(-.123,-.008,1.025)
    cam.width=18.3
    cam.locator=27.1
    cam.finish=float(b>82.)
    return b,cam
def backgrounds(width0,ids):
    a=Alps(width0,n=488 if width0<1000 else 820,samples=4)
    e=dry()
    e.use(7)
    for i in ids:
        budget(ROOT)
        b,c=camera(i,e)
        print(i,'marker',a.pilot(c).round(2),flush=True)
        yield i,a.frame(c,b*BEAT)
def type_layer(image,version):
    h,w=image.shape[:2]
    frame=cv.cvtColor(image,cv.COLOR_RGB2RGBA)
    info=g.sk.ImageInfo.Make(w,h,g.sk.ColorType.kRGBA_8888_ColorType,g.sk.AlphaType.kPremul_AlphaType)
    surface=g.sk.Surface.MakeRasterDirect(info,frame,frame.strides[0])
    c=surface.getCanvas()
    c.scale(w/1920.,h/1080.)
    if version==1:
        logo(c,355.,427.,415.,W)
        txt(c,'FLYOVER',541.,629.,818./width('FLYOVER',1.,'Drive',-.018),W,'Drive',-.018)
    elif version==2:
        logo(c,476.,536.,665.,W)
        txt(c,'STELVIO',343.,718.,418./width('STELVIO',1.,'Drive',-.013),O,'Drive',-.013)
    elif version==3:
        logo(c,512.,794.,726.,W)
    elif version==4:
        logo(c,311.,574.,338.,W)
        txt(c,'FLYOVER',466.,737.,668./width('FLYOVER',1.,'Drive',-.018),W,'Drive',-.018)
    elif version==5:
        logo(c,416.,366.,550.,W)
        txt(c,'RIDE IT',458.,577.,658./width('RIDE IT',1.,'Drive',-.016),W,'Drive',-.016)
        txt(c,'AGAIN.',446.,806.,710./width('AGAIN.',1.,'Drive',-.016),O,'Drive',-.016)
    elif version==6:
        logo(c,340.,533.,383.,W)
        txt(c,'FLYOVER',513.,728.,770./width('FLYOVER',1.,'Drive',-.018),W,'Drive',-.018)
    elif version==7:
        logo(c,515.,688.,774.,W)
    surface.flushAndSubmit()
    return frame[:,:,:3].copy()
def study(ids,versions,w=448,out='cover'):
    cols=min(3,len(versions) if len(versions)>1 else len(ids))
    cells=[]
    for i,base in backgrounds(w,ids):
        for v in versions:
            art=type_layer(base,v)
            cells.append(np.vstack([bar(w,'Camera  '+str(i)+'       Type  '+str(v)),art]))
    while len(cells)%cols:cells.append(np.zeros_like(cells[0]))
    save(np.vstack([np.hstack(cells[i:i+cols]) for i in range(0,len(cells),cols)]),V/(out+'.jpg'))
def finish(index,arrival,out):
    base=next(backgrounds(1920,[index]))[1]
    result=type_layer(base,arrival)
    save(result,ROOT/out)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ids',type=int,nargs='+',default=list(range(len(COVERS))))
    p.add_argument('--versions',type=int,nargs='+',default=[1])
    p.add_argument('--width',type=int,default=448)
    p.add_argument('--key',default='cover-a')
    p.add_argument('--finish')
    o=p.parse_args()
    if o.finish:finish(o.ids[0],o.versions[0],o.finish)
    else:study(o.ids,o.versions,o.width,o.key)

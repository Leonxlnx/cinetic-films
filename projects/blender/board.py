"""Still tests before committing the rolling edit. Same camera, geometry,
letterforms, objects and surfaces used by the film."""
from pathlib import Path
import math,sys,time
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent))
sys.path.insert(0,str(B/'studio'))
import guard
guard.gentle()
import editor as E
from optics import *
from PIL import Image,ImageDraw

mat=Pose(shade=1,gridOpacity=.6,grain=.004,vignette=0,glow=0,cavity=.4,ui=1.6)
clay=Pose(shade=0,chosen=1,grain=.003,vignette=0,glow=0,cavity=.22,ui=1.6,slide=0,cell=0)
open_=replace(clay,az=factory()[0],el=factory()[1],size=(32,32,32),aim=(-.6622,-1.472,.0214),
              dist=588.418,span=1033.5,dest=(789.,501.),stage=0,bevel=0,cavity=0,ui=1)
orange=tuple(i/255 for i in [246,90,24])
hsv=E.colorsys.rgb_to_hsv(*orange)
views={
    'start':open_,
    'bevel':replace(clay,stage=0,az=27,el=21,span=258,dist=298,dest=(547,545),bevel=.96,ui=2.58),
    'array':replace(clay,stage=2.1,az=-16,el=22,span=60,dist=210,aim=(-41,-20,11),dest=(524,503),
                    chosen=3,array=10,ui=2.6),
    'inset':replace(clay,stage=6.30,az=-24,el=23,span=108,dist=177,aim=(6,-23,1),dest=(1030,583),
                    lensEdit=1,edit=1,chosen=5,slide=6.,cell=3.0,ui=1.8),
    'node':replace(mat,az=24,el=18,span=197,dist=250,dest=(553,530),gridOpacity=.38,chosen=0),
    'wheel':replace(mat,az=-39,el=25,span=157,dist=231,dest=(638,550),gridOpacity=.27,chosen=0),
    'power':Pose(az=-22,el=17,span=233,dest=(542,505),swing=32,key=.97,fill=.44,rim=1.4,ui=2.45),
    'time':replace(mat,az=37,el=13,span=241,dist=300,dest=(943,351),chosen=5,ui=2.,focus=34),
    'eye':Pose(az=-5,el=6,roll=8,span=45,dist=133,aim=(8.5,-35,-1.45),iris=17,swing=53,aperture=24),
    'hero':Pose(az=18,el=15,span=204,aim=(0,-6,0),dist=304,swing=22.).focus_on((8,-36,3),13),
}
def overlay(k,c,p):
    if k=='start':
        E.layout(c,p)
        E.pointer(c,915,567,1.24)
    elif k=='bevel':
        q=E.properties(c,1135,8,2.38,'Bevel',amount=p.bevel*.2,segments=12,hover=True,drag=True)
        E.pointer(c,q[0]+82,q[1],1.81,.68,'slide')
    elif k=='array':
        q=E.properties(c,1124,-5,2.4,'Array',count=p.array,drag=True)
        E.pointer(c,q[0]+95,q[1],1.93,.69,'slide')
    elif k=='inset':
        E.start(c,0,0,1.72)
        E.viewport(c,p,1920/1.72,1130/1.72,edit=True,caption='Front cell')
        E.finish(c)
        E.pointer(c,1448,463,2.14,.36,'cross')
    elif k in ('node','wheel'):
        E.shader_ground(c,1138,0,785,1080,26,2,7)
        E.box(c,1137,0,3,1080,'161616')
        E.shader_node(c,1217,107,2.58,'F65A18',.04,.43,'Roughness' if k=='node' else 'color',
                      'Roughness' if k=='node' else '',dest=(2080,298))
        if k=='wheel':
            q=E.picker(c,1312,183,2.34,*hsv)
            E.pointer(c,*q,1.7,.3)
        else:E.pointer(c,1548,362,1.96,.6,'slide')
    elif k=='power':
        q=E.properties(c,1150,-28,2.37,'Area',power=790,drag=True)
        E.pointer(c,q[0]+78,q[1],1.8,.8,'slide')
    elif k=='time':
        a,b=E.filmstrip(c,2,712,1916,2.52,37,play=True)
        E.pointer(c,a[0]-34,a[1]+6,1.90)
    return c

def proof(dest,width_,n,keys=None):
    out=B/'proofs'/dest
    out.mkdir(exist_ok=True,parents=True)
    imgs=[]
    seq=keys or list(views)
    with Eye(width_) as eye:
        for i,k in enumerate(seq):
            if i%4==0:guard.budget(B,10)
            p=views[k];t=time.perf_counter()
            a=eye.render(p,n).copy()
            surf,c=E.on_image(a)
            overlay(k,c,p)
            surf.flushAndSubmit()
            image=Image.fromarray(a[:,:,:3])
            image.save(out/(k+'.png'),compress_level=2)
            imgs.append(image.resize((720,405),Image.Resampling.LANCZOS))
            print(k,round(time.perf_counter()-t,3),'s',flush=True)
        print(guard.report(B))
    grid=Image.new('RGB',(1444,409*math.ceil(len(seq)/2)-4),(15,15,15))
    for i,im in enumerate(imgs):grid.paste(im,(724*(i%2),409*(i//2)))
    grid.save(out/'board.jpg',quality=95,subsampling=0)
if __name__=='__main__':
    proof(sys.argv[1] if len(sys.argv)>1 else 'board',int(sys.argv[2]) if len(sys.argv)>2 else 1152,
          int(sys.argv[3]) if len(sys.argv)>3 else 3,sys.argv[4:] or None)


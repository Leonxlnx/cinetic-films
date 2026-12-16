"""Optical read studies of the demo's actual event listener in cut glass."""
from gate import *
import touch
import path as bent
import sys
CONFIG=[
    (960.,118.,0x6da4d4,0.,.32,88.),
    (821.,98.,0x89b2dd,0.,.36,88.),
    (793.,104.,0x709dcc,0.,.33,91.),
    (944.,118.,0x35587d,0.,.29,84.),
]
def environment_for(scene,choice):
    scene.clear((.0,.0,.0))
    ui=scene.ui
    target=TAP[15].strip()
    key=target.split(' ')[0]
    assert key=='mark.onclick'
    position,size,faint,drift,opacity,small=choice
    ws=ui.press.width(key,size,'mono',.0)
    colors=[0xf1fbff if i<len(key) else faint for i in range(len(target))]
    x=position+drift*(2.*coast(scene.now*60.,2036.,2116.)-1.)
    ui.text(target,x-ws*.5,540.,size,'mono',0xffffff,1.,track=.0,parts=colors)
    for i,ln in [(-1,15),(1,17),(2,18)]:
        label=TAP[ln-1].strip()
        ui.text(label,960.+(x-position)*.73,540.+192.*i,small,'mono',0xb7e6ff,opacity if i==1 else .141,track=.0,ax=.5)
    scene.keep('fore')
    scene.clear()
def board(key,opts,frames,width=390,fmt='preview',crop=None):
    camera=Camera(FORMATS[fmt])
    w=width
    h=round(width*9/16.) if not crop else round(width*(crop[3]-crop[1])/(crop[2]-crop[0]))
    out=Image.new('RGB',(len(opts)*w,len(frames)*(h+18)),(31,35,46))
    pen=ImageDraw.Draw(out)
    for i,choice in enumerate(opts):
        touch.environment=lambda scene: environment_for(scene,choice)
        for j,f in enumerate(frames):
            room()
            pt=(i*w,j*(h+18))
            img=camera.picture(f)
            if crop:img=img.crop(crop)
            if img.width!=w:img=img.resize((w,h),Image.Resampling.LANCZOS)
            out.paste(img,pt)
            pen.text((pt[0]+5,pt[1]+h+2),f'F{f}    {i}',font=font(11))
    out.save(V/(key+'.jpg'),quality=98,subsampling=0)
    camera.finish()
if __name__=='__main__':
    board('listeners',CONFIG,[2045,2056,2075,2093,2105])

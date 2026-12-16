"""Purposefully sparse stills with different degrees of scattering and curl."""
from pathlib import Path
import math,sys,io,json,re
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
import garden
from studio import FULL_BOX,before_edit
from experience import finished_pose
from opening import blade_pose
from construction import middle_pose
from anatomy import run as anatomy

W,H=1920,1080
SPOTS=[
    (754,807,174,743,712),
    (875,712,229,920,635),
    (2078,445,139,1068,705),
    (2307,508,62,919,893),
]
VARIATIONS=(0.,.83,1.52)
CENTERS=[
    (875,980,341,398,271),
    (2037,748,320,425,284),
    (2258,736,327,435,292),
    (2338,743,326,430,292),
]

PETAL=[
    (583,448,11,1016,1030),
    (590,598,27,715,940),
    (595,642,74,604,835),
]
def render(tag='silk1',field='SILK'):
    generate=garden.shader
    def study(name,*args,**kwargs):
        out=generate(name,*args,**kwargs)
        if field=='SHOULDER':
            out=out.replace('vec3 specimen(vec2 q,float id){','uniform float SHOULDER;\nvec3 specimen(vec2 q,float id){')
            out=out.replace('.545*ink.z*(1.-smoothstep(.376,.903,t))',
                '(SHOULDER<.1?.47*(1.-smoothstep(.534,.804,t)):SHOULDER<.9?.545*(1.-smoothstep(.376,.903,t)):.485*(1.-smoothstep(.28,.976,t)))*ink.z')
        return re.sub(r'const float '+field+r' = [\d.]+;','uniform float '+field+';',out)
    garden.shader=study
    guard.budget(Z,10)
    r=garden.Garden(W,H,3,cached=True)
    sheet=[]
    try:
        for index,x,y,w,h in dict(SILK=SPOTS,CORE=CENTERS,SHOULDER=PETAL)[field]:
            if index<=480:p,view=blade_pose(index),None
            elif index<596:p,view=middle_pose(index),None
            elif index<1009:p,view=before_edit(index),FULL_BOX
            else:p,view=finished_pose(index),None
            p.matte=0.
            if index>713:p.dusk=1.-.78*math.exp(-((index-2018.)/60.)**2)
            cells=[]
            for level in (VARIATIONS if field=='SILK' else (0.,.735,1.)):
                r.last_model=None
                r.last_shadow=None
                for target in (r.record,r.plant,r.sun_plant,r.veil):
                    if field in target:target[field].value=level
                frame=r.render(p,view)
                area=frame[y:y+h,x:x+w]
                cv.imwrite(str(Z/'review'/f'{tag}-{index}-{level:.2f}.jpg'),area,[cv.IMWRITE_JPEG_QUALITY,98])
                tile=cv.resize(area,(455,round(455*h/w)),interpolation=cv.INTER_AREA)
                tile=cv.copyMakeBorder(tile,3,22,3,3,cv.BORDER_CONSTANT,value=(29,29,30))
                cv.putText(tile,f'{index}    {level:.2f}',(9,tile.shape[0]-6),cv.FONT_HERSHEY_SIMPLEX,.45,(239,237,236),1,cv.LINE_AA)
                cells.append(tile)
            sheet.append(np.hstack(cells))
            print(index,'compared',r.ctx.error,flush=True)
    finally:
        r.close()
        garden.shader=generate
    cv.imwrite(str(Z/'review'/(tag+'-sheet.jpg')),np.vstack(sheet),[cv.IMWRITE_JPEG_QUALITY,97])
if __name__=='__main__':
    if '--shoulder' in sys.argv:render(sys.argv[1],'SHOULDER')
    elif '--core' in sys.argv:render(sys.argv[1],'CORE')
    else:
        render(sys.argv[1])
        if len(sys.argv)>2:anatomy(sys.argv[2])

"""Examine the punctuation handoff in context at small scale."""
from lock import *
from types import SimpleNamespace
import rally
import subprocess as sp
from rally import LAND

def dot(c,b,target,ink,low):
    p=step(b,85.95,LAND)
    t=timing(step(p,.13,1.),.43,.04,.68,.96)
    u=sin(pi*step(p,0.,.37))**2
    z=601 if low else 645
    cx=960.-.360375*z*.911
    cy=827. if low else 498.
    x=mix(target,cx,t)+14.*u
    y=mix(703.5,cy,t)+(114. if low else 166.)*sin(pi*p)*(1.-.73*ramp(p,.62,1.))
    r=22.5+49.*t**1.69
    disk(c,x,y,r,ink)
    return x,y,r

def options(c,b,j):
    low=j>0
    if b<LAND:
        rally.full_stop=lambda canvas,age,target,col:dot(canvas,age,target,col,low)
        rally.closing(SimpleNamespace(c=c,fg=c,center=b),b)
        return
    c.clear(color(W))
    a=arrival(b,LAND,88.86)
    if low:
        lockup(c,960.,783.+44.*(1.-a),601.*mix(.911,1.,a))
        if j==1:
            t=arrival(b,87.57,89.54)
            txt(c,'Smart animate',960.,378.+65.*(1.-t),211.,0x16161A,'Display',-.039,o=ramp(b,87.57,88.63))
        else:
            c.save()
            box(c,0.,210.,1920.,260.)
            x0=960.-width('Smart animate',211.,'Display',-.039)*.5
            x1=960.+width('Smart animate',211.,'Display',-.039)*.5
            for i,word in enumerate(('Smart','animate')):
                h=out(b,87.03+.25*i,87.03+.25*i+.9/B)
                txt(c,word,(x0,x1)[i],378.+191.*(1.-h),211.,0x16161A,'Display',-.039,i)
            c.restore()
    else:
        lockup(c,960.,432.+66.*(1.-a),645.*mix(.911,1.,a))
        txt(c,'Smart animate',960.,755.+39.*(1.-arrival(b,87.75,89.81)),83.,0x16161A,'Display',-.039,o=ramp(b,87.75,88.89))

def prove():
    rows=3;w=384;h=216
    gap=8;ht=rows*h+(rows-1)*gap
    out=S/'signature-study.mp4'
    cells=(85.91,86.21,86.46,86.73,87.,87.48,87.81,88.16,88.58,89.76)
    atlas=np.full((2*ht+gap,(w+gap)*5-gap,3),193,np.uint8)
    f0=round(85.3*B*FPS);f1=f0+168
    pii={round(b*B*FPS):i for i,b in enumerate(cells)}
    arr=np.zeros((h,w,4),'uint8')
    info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,arr,w*4)
    c=surface.getCanvas()
    c.scale(w/1920.,w/1920.)
    buff=np.full((ht,w,3),193,np.uint8)
    music=S/'master.wav'
    cmd=['ffmpeg','-v','error','-y','-threads','1','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{ht}','-r','60','-i','-']
    if music.exists():cmd+=['-ss',str(f0/FPS),'-t',str((f1-f0)/FPS),'-i',str(music),'-c:a','aac','-b:a','192k']
    cmd+=['-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-threads','1','-preset','fast','-crf','15',str(out)]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for i in range(f0,f1):
            guard.budget(ROOT)
            b=i/(B*FPS)
            for j in range(3):
                y=j*(h+gap)
                options(c,b,j)
                buff[y:y+h,:,:]=arr[:,:,:3]
            if i in pii:
                k=pii[i]
                x=k%5*(w+gap);y=(k//5)*(ht+gap)
                atlas[y:y+ht,x:x+w]=buff
            p.stdin.write(buff.tobytes())
        p.stdin.close()
        if p.wait():raise ValueError('encode')
    cv.imwrite(str(S/'signature-study.png'),atlas)
if __name__=='__main__':prove()

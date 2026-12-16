"""Small diagnostic for the red and green channel weave."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from reply import *
from ribbon import screen,S
def image(t,mask,w=416,mode=0):
    px=np.float32(1920./w)
    y,x=(np.mgrid[:w*9//16,:w].astype('f')+.5)*px
    x-=960.;y-=540.
    aa=px*.72
    turn=ease(t,43.95,44.96)
    straight=ease(t,45.21,46.55)
    phase=ease(t,44.03,45.82)
    orbit=turn*(1.-straight)
    rot=-.452*orbit
    zoom=1.+.82*ease(t,45.16,46.4)
    qx=(x*cos(rot)+y*sin(rot))/zoom
    qy=(y*cos(rot)-x*sin(rot))/zoom
    perspective=1.+orbit*(qx*.000434-qy*.000158)
    qx=qx/perspective;qy=qy/perspective
    band=np.zeros((3,*x.shape),'f');line=0
    for j in (0,1):
        sign=2.*j-1.
        z=(5.56,4.83)[j]
        x0=(-264.,151.)[j]
        y0=(-218.,186.)[j]
        plane=turn
        center=mix(x0,0.,plane)
        a=(91.,130.)[j]
        half=mix(z*a,1340.,plane)
        u=(qx-center)/half
        time=t-(.25-.033*sign)*u*sign
        spin=S(43.71+j*.27,44.48+j*.27,time)
        wave=qx*(.00334-.00211*straight)-2.84+phase*5.79
        rise=np.sin(wave)
        period=np.cos(wave)
        base=mix(y0,sign*rise*177.,plane)*(1.-straight)
        height=mix(z*54.,(202.+straight*176.)*(.105+.893*(period*period+.014)**.5),plane)
        height=mix(height,374.,straight)
        count=31.
        index=(u*.5+.5)*count
        mid=np.floor(index)+.5
        slot=index-mid
        cover=np.cos(spin*np.pi)
        width=(.5-.042*spin)*np.maximum(abs(cover),.026)
        slat=(abs(slot)-width)*2.*half/count
        place=(qy-base)/height
        xg=(mid+slot/np.maximum(abs(cover),.085))/count*2.-1.
        s=cv.remap(mask,(xg*a+160)*7-.5,(place*54+64+j*128)*7-.5,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=-500)/7.*z
        glyph=np.maximum(-s,(abs(place)*54.-60.)*z)
        rect=(abs(place)-.89)*height
        rounding=spin*(14.+13.*orbit)
        bevel=np.sqrt(np.maximum(0.,rect+rounding)**2+np.maximum(0.,slat+rounding)**2)-rounding
        corner=(np.minimum(np.maximum(rect+rounding,slat+rounding),0.)+bevel)
        rect=np.maximum(rect,corner)
        local=np.where(spin>.5,rect,glyph)
        far=(abs(u)-1.)*half
        dist=np.maximum(np.maximum(local,slat),far)
        dist=np.where(spin<.001,glyph,dist)
        if mode==1:
            edge=np.maximum(local,far)
            k=S(.07,.22,spin)
            dist=mix(edge,dist,k)
        main=S(aa,-aa,dist)
        stamp=slot/np.maximum(width*2.,.01)
        cap=np.cos(stamp*3.114)
        book=np.exp(-((stamp+.41)/.064)**2)
        light=(.761+.119*np.cos(wave)*sign+.13*np.sin(spin*np.pi)+.117*cap+.118*book)
        light=mix(light,.98-.074*cap,straight)
        core=mix(1.,light,spin)
        glow=np.exp(-abs(dist)*.096)
        tone=np.clip(main*core+glow*.102,0.,1.)
        band[j]=tone
        line=line+glow*.031+spin*main*book*.079
    img=screen(band)
    img+=line[:,:,None]
    return np.uint8(np.clip(img*255,0,255))[:,:,::-1]
if __name__=='__main__':
    field=wordmask().astype('f')
    times=[43.69,44.18,44.41,44.61,44.97,45.26,45.77,46.42]
    pictures=[image(t,field,384,1) for t in times]
    cv.imwrite(str(F/'duetB.png'),np.vstack([np.hstack(pictures[k:k+2]) for k in range(0,len(times),2)]))

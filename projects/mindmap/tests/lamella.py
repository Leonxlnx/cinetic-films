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
    turn=ease(t,43.72,44.94)
    straight=ease(t,45.21,46.76)
    phase=ease(t,44.18,45.78)
    orbit=turn*(1.-straight)
    rot=-.261*orbit
    zoom=1.+.82*ease(t,45.16,46.4)
    qx=(x*cos(rot)+y*sin(rot))/zoom
    qy=(y*cos(rot)-x*sin(rot))/zoom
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
        time=t-(.25+.133*sign)*u*sign
        spin=S(43.83+j*.21,44.59+j*.21,time)
        wave=qx*(.00477-.00372*straight)-1.88+phase*6.28
        rise=np.sin(wave)
        period=np.cos(wave)
        base=mix(y0,sign*rise*196.,plane)*(1.-straight)
        height=mix(z*54.,(212.+straight*176.)*(.111+.886*(period*period+.014)**.5),plane)
        height=mix(height,374.,straight)
        count=31.
        index=(u*.5+.5)*count
        mid=np.floor(index)+.5
        slot=index-mid
        cover=np.cos(spin*np.pi)
        width=(.5-.062*spin)*np.maximum(abs(cover),.07)
        slat=(abs(slot)-width)*2.*half/count
        place=(qy-base)/height
        xg=(mid+slot/np.maximum(abs(cover),.085))/count*2.-1.
        s=cv.remap(mask,(xg*a+160)*7-.5,(place*54+64+j*128)*7-.5,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=-500)/7.*z
        glyph=-s
        rect=(abs(place)-.89)*height
        local=np.where(spin>.5,rect,glyph)
        far=(abs(u)-1.)*half
        dist=np.maximum(np.maximum(local,slat),far)
        dist=np.where(spin<.001,glyph,dist)
        if mode==1:
            edge=np.maximum(local,far)
            k=S(.07,.22,spin)
            dist=mix(edge,dist,k)
        main=S(aa,-aa,dist)
        light=(.824+.149*np.cos(wave)*sign+.12*np.sin(spin*np.pi))
        core=mix(1.,light,spin)
        glow=np.exp(-abs(dist)*.136)
        tone=np.clip(main*core+glow*.102,0.,1.)
        band[j]=tone
        line=line+glow*.027
    img=screen(band)
    img+=line[:,:,None]
    return np.uint8(np.clip(img*255,0,255))[:,:,::-1]
if __name__=='__main__':
    field=wordmask().astype('f')
    times=[43.69,43.99,44.17,44.31,44.49,44.68,44.91,45.21,45.57,46.5]
    pictures=[image(t,field,384,1) for t in times]
    cv.imwrite(str(F/'duetA.png'),np.vstack([np.hstack(pictures[k:k+2]) for k in range(0,len(times),2)]))


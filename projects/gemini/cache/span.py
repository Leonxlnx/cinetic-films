from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import weave,interface as ui
from sequence import *
def lettering_boxes(pages):
    tables=[]
    for channel in (0,1):
        field=[]
        for img in pages:
            n=img.shape[1]/1920.
            for left,right in ((-960.,-410.),(-410.,410.),(410.,960.)):
                x0=round((left+960.)*n);x1=round((right+960.)*n)
                mask=cv.compare(np.ascontiguousarray(img[:,x0:x1,channel]),92,cv.CMP_GT)
                u,v,w,h=cv.boundingRect(mask)
                if w*h<1:raise ValueError('A moving label has no visible ink.')
                x=(u+x0+.5*w)/n-960.;y=(v+.5*h)/n-144.
                scale=144./137. if channel else 1.
                field.append((x,y*scale,w/n,h*scale/n))
        tables.append(a(field))
    return tables
def activate(s):
    original=weave.masters
    pages=[]
    def chart(i,n):
        result=original(i,n)
        pages.append(result)
        return result
    draw=s.program
    def program(file,vert):
        return draw('cache/span.glsl',vert)
    s.program=program
    weave.masters=chart
    s.bank.pop('weaver')
    p,d,b=weave.mesh(s)
    weave.masters=original
    s.program=draw
    for name,value in zip(('printFrame','uiFrame'),lettering_boxes(pages)):
        print(name,value.round(2),flush=True)
        p[name].write(value.tobytes())
def board(frames):
    started=time.monotonic();s=Stage(576)
    w=402;h=226
    result=Image.new('RGB',(2*w+5,(h+3)*len(frames)-3),(47,53,66))
    for k in range(2):
        if k:activate(s)
        for j,index in enumerate(frames):
            guard.budget(D)
            if k:
                dt=.421/(4*FPS)
                gate=lambda t:step(ui.TYPE-.652,ui.TYPE-.026,t)
                s.bank['weaver'][0]['whiteLimits'].value=(gate(index/FPS-dt),gate(index/FPS+dt))
            x=frame(s,index,2)
            v=Image.fromarray(x).resize((w,round(w*9./16.)),Image.Resampling.LANCZOS)
            result.paste(v,(k*(w+5),j*(h+3)))
    result.save(D/'cache/spanBC.png')
    print(round(time.monotonic()-started,3))
if __name__=='__main__':board((602,606,608,610,614))

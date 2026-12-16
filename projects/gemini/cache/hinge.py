from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import interface as ui
from typecase import *
import inspect,time
def alternate(mode):
    cmd=inspect.getsource(ui.query)
    source=inspect.getsource(ui.prompt_cam)
    if mode==1:
        cmd=cmd.replace('PRESS+.073,PRESS+.358','PRESS+.043,PRESS+.308')
        cmd=cmd.replace('PRESS+.121,PRESS+.223','PRESS+.139,PRESS+.236')
    if mode>=2:
        cmd=cmd.replace('PRESS+.073,PRESS+.358','PRESS+.062,PRESS+.294')
        cmd=cmd.replace('PRESS+.121,PRESS+.223','PRESS+.156,PRESS+.234')
        cmd=cmd.replace('PRESS+.081,PRESS+.21','PRESS+.088,PRESS+.204')
        source=source.replace('14.791,-1511.,-308.,6.173','14.774,-1005.,-221.,5.166')
        source=source.replace('14.862,-392.,-119.,3.91','14.848,-211.,-57.,3.615')
    d=vars(ui).copy()
    if mode==3:
        import types
        cmd=cmd.replace('PRESS+.156,PRESS+.234','PRESS+.144,PRESS+.228')
        cmd=cmd.replace('            c.translate(-134.*answered,-56.*answered)\n','')
        cmd=cmd.replace('click,False,hover,False)','click,False,hover,False,answered)')
        g=vars(ui.g).copy()
        controls=inspect.getsource(ui.g.prompt).replace('bg=True','bg=True,sent=.0')
        controls=controls.replace("    icon(c,'add',","    c.save();c.translate(297.*sent,-56.*sent)\n    icon(c,'add',")
        controls=controls.replace("    label(c,'Fast',","    c.restore()\n    c.save();c.translate(-134.*sent,-56.*sent)\n    label(c,'Fast',")
        controls=controls.replace("338.,-78.,17.,INK)","338.,-78.+63.*sent,17.,INK)")+'    c.restore()\n'
        exec(controls,g)
        d['g']=types.SimpleNamespace(**g)
        (D/'cache/hinge-lines.txt').write_text(source+'\n'+cmd+'\n'+controls,'utf8')
    exec(source,d);exec(cmd,d)
    return d['query']
start=time.monotonic()
w=288;h=162
times=np.arange(887,893)/60
grid=Image.new('RGB',(2*w+6,len(times)*(h+1)),(43,54,67))
for j in range(2,4):
    draw=alternate(j)
    count=[]
    for i,t in enumerate(times):
        pg,c=sheet(1920.,1080.,w/1920.)
        c.translate(960.,540.);draw(c,t)
        img=Image.fromarray(pixels(pg))
        count.append(int(np.count_nonzero(np.array(img)[:,:,0]>106)))
        grid.paste(img,((w+6)*(j-2),i*(h+1)))
    print(j,count)
print('art second',round(time.monotonic()-start,3))
grid.save(D/'cache/hinge.jpg',quality=96,subsampling=0)

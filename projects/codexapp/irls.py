from gate import *
from PIL import ImageDraw
def blade(shader):
    if 'frameLens('in shader:return source('iris.glsl')+'\n'+shader
    return source('iris.glsl')+'\n'+shader.replace('textureLod(back,focus,rack.y).rgb','frameLens(back,focus,rack.y)').replace('textureLod(fore,uv,rack.z).rgb','frameLens(fore,uv,rack.z)')
def comparison():
    runs=[(2465,886,547),(2470,797,548),(2475,774,535),(2482,1016,519),(2486,985,560),(2490,1032,531),(2496,1007,548)]
    width=454;height=229
    t=Image.new('RGB',(width*2,len(runs)*(height+19)),'#20232c')
    g=ImageDraw.Draw(t)
    for k in range(2):
        c=Camera(FORMATS['final'])
        if k:c.compile('stroke',blade(source('stroke.glsl')))
        for i,(f,x,y) in enumerate(runs):
            room()
            a=c.picture(f)
            u=x-width//2;v=y-height//2
            top=i*(height+19)
            t.paste(a.crop((u,v,u+width,v+height)),(width*k,top))
            g.text((k*width+6,top+height),str(f),fill='white')
        c.finish()
    t.save(V/'iris.png')
if __name__=='__main__':comparison()

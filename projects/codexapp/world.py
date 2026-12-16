"""Compare the transport of normal vectors at the source-to-site handoff."""
from gate import *
import paper as planes
def world():
    lens=Camera(FORMATS['preview'])
    pts=[945,954,964,974,998,1022,1038]
    w,h=544,306
    dst=Image.new('RGB',(w*2,(h+19)*len(pts)),'#202229')
    pen=ImageDraw.Draw(dst)
    def contour(scene):
        if 'sheet-print'in scene.programs:return
        vert=source('facet.vert').replace('void main(){',source('crease.glsl')+'\nvoid main(){')
        vert=vert.replace('    vec3 p=surface(u,v,j,a,k,inner,spin,stagger);\n    where=turn*p;',
            '''    vec3 p=path(u,v,j,a,k,inner,spin,stagger);
    where=p;
    vec2 printed=flatUV(u,v,j);
    foldData=vec4(printed,phase(printed,u,j,a),inner);''')
        vert=vert.replace('surface(a1','path(a1')
        vert=vert.replace('across=turn*dv;', 'across=dv;')
        vert=vert.replace('normal=turn*(n0*','normal=(n0*')
        frag='in vec4 foldData;\nuniform sampler2D code;\n'+source('facet.glsl')
        frag=frag.replace('    color=exposure(color);','    color=exposure(color);\n'+source('printed.glsl'))
        scene.compile('sheet-shadow',source('cast.glsl'),vert,scene.geo,scene.idx)
        scene.compile('sheet-print',frag,vert,scene.geo,scene.idx)
    contour(lens)
    for j in range(2):
        if j==1:
            lens.programs.pop('sheet-print')
            planes.cutpaper(lens)
        for i,f in enumerate(pts):
            room()
            img=lens.picture(f)
            at=(w*j,(h+19)*i)
            dst.paste(img.resize((w,h),Image.Resampling.LANCZOS),at)
            pen.text((at[0]+8,at[1]+h+2),f'{f}   '+('A','B')[j],font=font(11),fill='white')
    dst.save(V/'world.jpg',quality=95,subsampling=0)
    lens.finish()
if __name__=='__main__':world()

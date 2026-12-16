from listens import *
def patch(camera,warp,clear,glint,lift):
    construct(camera)
    vert=source('facet.vert')
    secondary='uniform int start;\n'+vert.replace('float j=float(gl_InstanceID);','float j=float(gl_InstanceID+start);')
    prefix='uniform sampler2D bounce;\nuniform vec4 optical;\n'
    shades=source('facet.glsl')
    body=source('study/optical-source.test')
    body=body.replace('vec2 warp=direction.xy*vec2(.019,.028);',f'''float radius=length(subjective/vec2(740.,390.));
        radius=radius*inversesqrt(1.+radius*radius);
        vec2 warp=direction.xy*vec2(.019,.028)*(1.+{warp}*radius*radius);
        warp+=vec2(.00018,.00011)*subjective*radius*radius*{clear};''')
    body=body.replace('pigment*=1.-.72*darkLine;',f'''pigment*=1.-{lift}*darkLine;''')
    body=body.replace('pigment+=mix(farImage,nearImage,hero);',f'''float track=bell((window.y+.26*window.x-.132)/.179);
        nearImage*=1.+track*{glint};
        pigment+=mix(farImage,nearImage,hero);''')
    crystal=prefix+'uniform sampler2D panelImage;\nuniform vec4 panel;\nuniform sampler2D under;\n'+shades.replace('    color=exposure(color);','    color=exposure(color);\n'+body)
    camera.compile('sapphire',crystal,secondary,camera.geo,camera.idx)
def study(key,opts,frames,width=390,fmt='preview',crop=None):
    camera=Camera(FORMATS[fmt])
    w=width
    h=round(width*9/16.) if not crop else round(width*(crop[3]-crop[1])/(crop[2]-crop[0]))
    out=Image.new('RGB',(len(opts)*w,len(frames)*(h+18)),(31,35,46))
    pen=ImageDraw.Draw(out)
    for i,(choice,look) in enumerate(opts):
        touch.environment=lambda scene: environment_for(scene,choice)
        patch(camera,*look)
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
X=[
    (CONFIG[3],(.0,.0,.0,.72)),
    ((956.,123.,0x243965,24.,.244,84.),(1.46,.133,.73,.789)),
    ((942.,124.,0x293960,12.,.231,84.),(1.77,-.204,.81,.795)),
]
if __name__=='__main__':study('listeners-c',X,[2047,2067,2075,2101],467,'final',(230,280,1750,840))

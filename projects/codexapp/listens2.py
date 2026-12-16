from listens import *
def patch(camera,warp,clear,glint,lift):
    construct(camera)
    vert=source('facet.vert')
    secondary='uniform int start;\n'+vert.replace('float j=float(gl_InstanceID);','float j=float(gl_InstanceID+start);')
    prefix='uniform sampler2D bounce;\nuniform vec4 optical;\n'
    shades=source('facet.glsl')
    body=source('study/optical-source.test')
    body=body.replace('vec2 warp=direction.xy*vec2(.019,.028);',f'''float radius=min(1.,length(subjective/vec2(740.,390.)));
        vec2 warp=direction.xy*vec2(.019,.028)*(1.+{warp}*radius*radius);
        warp+=vec2(.00018,.00011)*subjective*radius*radius*{clear};''')
    body=body.replace('pigment*=1.-.72*darkLine;',f'''pigment*=1.-{lift}*darkLine;''')
    body=body.replace('pigment+=mix(farImage,nearImage,hero);',f'''float track=bell((subjective.x + 1210.*(panel.z-.53) + .43*subjective.y)/193.);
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
    ((945.,118.,0x35587d,23.,.29,84.),(.89,-.26,.32,.753)),
    ((942.,124.,0x334977,-44.,.22,86.),(1.43,-.49,.62,.792)),
    ((927.,122.,0x253460,26.,.26,83.),(1.74,.19,.91,.783)),
]
if __name__=='__main__':study('listeners-b',X,[2046,2056,2067,2075,2091,2104])

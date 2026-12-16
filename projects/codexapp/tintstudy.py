"""Small independent studies for the moving projection on the Aster site."""
from gate import *
import sys
marker='        dusk*=1.-.91*obsc;'
end='    outPixel=vec4(adaptiveSky(base,dusk,opts.w),1.);'
def picture_study(name,variants,frames,width=510,native=False,crop=None):
    camera=Camera(FORMATS['final' if native else 'preview'])
    x=width
    y=round(width*9/16.) if not crop else round(width*(crop[3]-crop[1])/(crop[2]-crop[0]))
    out=Image.new('RGB',(len(variants)*x,len(frames)*(y+20)),(34,35,46))
    pen=ImageDraw.Draw(out)
    for i,body in enumerate(variants):
        untinted=source('field.glsl').replace(source('tint_h.test').rstrip(),'')
        code=untinted.replace(marker,marker+'\n'+body)
        camera.compile('field',code)
        for j,f in enumerate(frames):
            room()
            pt=(i*x,j*(y+20))
            img=camera.picture(f)
            if crop:img=img.crop(crop)
            if img.width!=width:img=img.resize((x,y),Image.Resampling.LANCZOS)
            out.paste(img,pt)
            pen.text((pt[0]+5,pt[1]+y+2),f'F{f}    {i}',font=font(12))
    out.save(V/(name+'.png'))
    camera.finish()
if __name__=='__main__':
    sample=source('tint_a.test')
    picture_study('tint-a',['',sample,sample.replace('0.68','1.65')],[38,58,87,1046,1257,1949,2179],376)

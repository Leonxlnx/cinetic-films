"""Small isolated crops for inspecting edge response and chosen temporal shutter."""
from gate import *
from PIL import ImageFilter
LINEAR="""
uniform sampler2D frame;
uniform float gain;
uniform vec2 taps;
out vec4 outPixel;
void main(){
    vec2 p=gl_FragCoord.xy/size;
    vec2 s=taps*.271;
    vec3 a=texture(frame,p+s).rgb+texture(frame,p-s).rgb
          +texture(frame,p+s*vec2(1.,-1.)).rgb+texture(frame,p+s*vec2(-1.,1.)).rgb;
    a=mix(.25*a,texture(frame,p).rgb,.18);
    outPixel=vec4(a*gain,1.);
}"""
GAMMA="""
uniform sampler2D frame;
out vec4 outPixel;
vec3 encode(vec3 color){return pow(max(color,vec3(.0)),vec3(1./2.2));}
void main(){
   vec2 p=gl_FragCoord.xy/size;
   vec2 d=1./size;
   vec3 c=encode(texture(frame,p).rgb);
   vec3 a=encode(texture(frame,p+vec2(d.x,0.)).rgb);
   vec3 b=encode(texture(frame,p-vec2(d.x,0.)).rgb);
   vec3 k=encode(texture(frame,p+vec2(0.,d.y)).rgb);
   vec3 l=encode(texture(frame,p-vec2(0.,d.y)).rgb);
   vec3 peak=max(max(a,b),max(k,l)), low=min(min(a,b),min(k,l));
   vec3 profile=4.*c-a-b-k-l;
   // Local luminance range caps outlines. No halo against solid white.
   vec3 candidate=c+.107*profile;
   c=clamp(candidate,min(low,c),max(peak,c));
   c+=.0032*(hash(gl_FragCoord.xy)-.5);
   outPixel=vec4(c,1.);
}"""
def reserve(cam):
    cam.orig={key:cam.programs[key]for key in ('resolve','flat')}
    cam.compile('crisp',LINEAR)
    cam.compile('edge',GAMMA)
def dial(cam,i):
    if i==3 or i==1:cam.programs['resolve']=cam.programs['crisp']
    else:cam.programs['resolve']=cam.orig['resolve']
    if i>=2:cam.programs['flat']=cam.programs['edge']
    else:cam.programs['flat']=cam.orig['flat']
def compare(cam,key,spots,modes=(0,1,3),crop=(436,156)):
    w,h=crop
    dst=Image.new('RGB',(len(modes)*w,len(spots)*(h+21)),'#202226')
    p=ImageDraw.Draw(dst)
    for j,(f,x,y) in enumerate(spots):
        room()
        for i,k in enumerate(modes):
            dial(cam,k)
            pic=cam.picture(f)
            u,v=round(x*pic.width/1920),round(y*pic.width/1920)
            l=min(pic.width-w,max(0,u-w//2))
            t=min(pic.height-h,max(0,v-h//2))
            thumb=pic.crop((l,t,l+w,t+h))
            dst.paste(thumb,(i*w,j*(h+21)))
            p.text((i*w+8,j*(h+21)+h+3),f'{f}   {k}',fill='white',font=font(11))
    dst.save(V/(key+'.png'))
def main(target):
    cam=Camera(FORMATS[target])
    reserve(cam)
    compare(cam,'edge'+target,[
       (45,940,608),
       (131,1339,539),
       (245,1455,142),
       (316,941,478),
       (506,1060,543),
       (674,1153,349),
       (858,437,538),
       (2580,1117,527)])
    compare(cam,'edge2'+target,[
       (970,1207,565),
       (1285,1397,675),
       (1409,326,863),
       (1623,749,536),
       (1827,580,502),
       (2077,893,607),
       (2178,909,489),
       (2355,870,578)])
    cam.finish()
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--target',default='final')
    main(args.parse_args().target)

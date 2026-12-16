"""CPU relief projection for the shared letter face. Surface normals are from the true typeset outline."""
from plates import *
import hashlib
from dataclasses import dataclass
import cv2
cv2.setNumThreads(1)
BASE_SCALE=1.75
PAD=40.
ONE=title('One issue',278.,X,Y,weight=460)
TRIGGER=title('reopen.',285.,X,Y,weight=460)
FINAL=title('It’s fixed.',222.,X,Y,weight=460)
OUT=proj/'frames'
OUT.mkdir(exist_ok=True)
def bounds_of(text):
 l,t,r,b=text.ink
 a,b0=floor(l-PAD),floor(t-PAD)
 w=ceil((r+PAD-a)*BASE_SCALE)
 h=ceil((b+PAD-b0)*BASE_SCALE)
 return a,b0,w,h
def filename(text):
 v=hashlib.sha256(bytes(text.path.serialize())).hexdigest()[:12]
 return OUT/f'gradient-2-{v}.png'
def atlas(text):
 path=filename(text)
 if path.exists():return
 left,top,w,h=bounds_of(text)
 scale=BASE_SCALE
 # One anti-aliased shape sampled uniformly before any stage transform.
 d=Desk(w,h,TRANSPARENT,scale=scale)
 d.cv.translate(-left,-top)
 d.text(text,0xFFFFFFFF)
 cov=d.image().toarray()[:,:,3].astype('f4')/255.
 region=(cov>.5).astype('uint8')
 outside=cv2.distanceTransform(1-region,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
 inside=cv2.distanceTransform(region,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
 dist=outside-inside
 dist-=np.sign(dist)*.5
 sub=(cov>.012)&(cov<.988)
 dist[sub]=.5-cov[sub]
 dist=cv2.GaussianBlur(dist,(5,5),.64)/scale
 low=cv2.GaussianBlur(dist,(0,0),1.08*scale)
 nx=cv2.Sobel(low,cv2.CV_32F,1,0,ksize=3,scale=scale/8.)
 ny=cv2.Sobel(low,cv2.CV_32F,0,1,ksize=3,scale=scale/8.)
 norm=np.sqrt(nx**2+ny**2).clip(.09,None)
 nx/=norm;ny/=norm
 img=np.stack([127.5+127.*nx,127.5+127.*ny,127.5+4.75*dist],axis=-1)
 Image.fromarray(np.uint8(np.rint(img.clip(0,255)))).save(path,compress_level=2)
 print('atlas',path.name,text.text.encode('ascii','replace').decode(),w,h,path.stat().st_size,flush=True)
SS=sk.SamplingOptions(sk.FilterMode.kLinear)
@memo(8)
def decoder(path):
 image=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(path)))
 if not image:raise ValueError('Missing prepared relief data '+str(path))
 return image.makeRawShader(sk.TileMode.kClamp,sk.TileMode.kClamp,SS)
SRC="""
uniform shader info;
uniform float2 corner;
uniform float scale;
uniform float2 offset;
uniform float3 face;
uniform float3 wall;
uniform float3 edge;
uniform float travel;
uniform float bevel;
uniform float px;
uniform float sheen;
uniform float strata;

float3 sampleSolid(float2 p){
 float3 v=info.eval((p-corner)*scale).xyz;
 return (v*255.-127.5)/float3(127.,127.,4.75);
}
float band(float x, float r0, float r1){
 return 1.-smoothstep(r0,r1,abs(x));
}
float cover(float dist){
 return 1.-smoothstep(-.62*px,.62*px,dist);
}
half4 main(float2 p){
 float3 N=sampleSolid(p);
 float dist=N.b;
 float base=cover(dist);
 float projected=max(.01,dot(N.xy,offset));
 float x=clamp(dist/projected,0.,1.);
 float3 sideN=sampleSolid(p-offset*x);
 x=clamp(x+sideN.b/max(.32,dot(sideN.xy,offset)),0.,1.);
 float tip=sampleSolid(p-offset).b;
 float outside=cover(min(dist,tip));
 float lamination=.06+.07*sideN.x-.24*sideN.y;
 float3 side=wall*(.84+.19*sideN.x-.23*sideN.y);
 float facet=(1.-x);
 float k=band(x-.035,0.,.062)+.42*band(x-.93,.004,.064);
 float a=band(x-.34,.012,.06);
 float b=band(x-.67,.012,.06);
 side=mix(side,edge,.24*facet);
 side+=float3(.75,.79,1.)*max(0.,lamination)*(.74+.26*facet);
 side=mix(side,float3(.033,.039,.096),strata*(a+b)*.88);
 float3 contact=float3(.58,.68,1.)*band(x-.29,.0,.035)
            +float3(.51,.91,.79)*band(x-.62,.0,.035);
 side+=strata*.23*contact;
 side+=float3(.25,.33,.51)*k;
 // A brushed, restrained face. Broad soft boxes sit above, two narrow strip lights at grazing angles.
 float angle=smoothstep(-bevel,.05,dist);
 float3 n=normalize(float3(N.xy*angle,max(.14,1.-angle*angle*.87)));
 float2 q=p-float2(960.,540.);
 float m=(q.x-.81*q.y)*.00115;
 float plate=travel-m;
 float sheenA=.70*band(plate,.0,.24)+.30*band(plate+.23,.003,.12);
 float sheenB=.6*band(m+travel*.61-.025,.01,.34);
 float diffuse=.975-.105*(q.y*.007)+.034*q.x*.001;
 diffuse=clamp(diffuse,.74,1.12);
 float3 top=face*diffuse;
 top=mix(top,edge,(.02+sheenB*.12)*sheen);
 top+=float3(.24,.25,.30)*sheenA*sheen;
 float3 reflectNormal=float3(n.x*2.*n.z,n.y*2.*n.z,2.*n.z*n.z-1.);
 float leading=.12+.80*clamp(.24-(n.x*.31+n.y*.83),0.,1.);
 float vis=clamp(leading*.9+(.32*reflectNormal.z),.075,1.);
 float3 bevelColor=mix(wall,edge,vis);
 float topstrip=band(reflectNormal.y+.7+reflectNormal.x*.23,.02,.22);
 float lamp=band(reflectNormal.x+reflectNormal.y*.14+.52-.18*plate,.002,.138);
 float glint=band(plate+n.x*.52+n.y*.11,.015,.109);
 float3 spec=float3(.52,.67,.91)*(topstrip*.78+lamp*.46+glint*.93);
 bevelColor+=sheen*spec;
 top=mix(top,bevelColor,smoothstep(.03,.78,angle));
 float3 rgb=mix(side,top,base);
 return half4(clamp(rgb,0.,1.)*outside,outside);
}
"""
@memo(1)
def program():
 return sk.RuntimeEffect.MakeForShader(SRC)
def lincol(c):
 return sk.V3(*(k/255. for k in channels(c)))
def relief(d,ink=ONE,travel=0.,offset=(6.,11.),face=0xFFEBEFFD,wall=0xFF24284D,edge=0xFFC9D2FF,
  bevel=3.0,sheen=.9,strata=1.,opacity=1.,ss=1.):
 path=filename(ink)
 if not path.exists():raise FileNotFoundError('Prepare the relief in the queue before rendering.')
 l,t,w,h=bounds_of(ink)
 b=sk.RuntimeEffectBuilder(program());b.setChild('info',decoder(path))
 b.setUniform('corner',sk.V2(float(l),float(t)))
 b.setUniform('offset',sk.V2(*offset))
 b.setUniform('scale',BASE_SCALE)
 for key,value in [('face',face),('wall',wall),('edge',edge)]:b.setUniform(key,lincol(value))
 for key,value in [('travel',travel),('bevel',bevel),('px',1./(ss*d.scale)),('sheen',sheen),('strata',strata)]:
  b.setUniform(key,float(value))
 shader=b.makeShader()
 d.box(l,t,w/BASE_SCALE,h/BASE_SCALE,shader,a=opacity)
def demo(d,f):
 p=int(f)
 moods=[(0xFF5C67D0,0xFFECF1FF,0xFF202858,0xFFACB9FF),(0xFF12132B,PALE,0xFF1C255F,0xFFB8DCFF),
        (PAPER,0xFF515FCC,0xFF262C79,0xFF92A4FF),(0xFF31388A,0xFF929CFF,0xFF1D2258,0xFFBAC6FF)]
 ground,face,wall,edge=moods[p%4]
 u=(p%4-1.6)*.31
 d.field(grad((246.,1148.),(1757.,73.),color(ground,BLACK,.28),ground,color(ground,IRIS,.23)))
 for j in range(2):
  h=(1.-2.*j)*420.
  acetate(d,h,.42,70.,478.,u*450.,edge,-1. if j else 1.)
 with d.pose(10.,23.):d.text(ONE,BLACK,.37,blur=14.)
 with d.pose(5.,15.):d.text(ONE,BLACK,.27,blur=5.)
 relief(d,ONE,u,(7.,13.),face,wall,edge,4.,1.,1.)
def prepare():
 guard.budget(proj,10)
 for text in (ONE,TRIGGER,FINAL):
  atlas(text);guard.budget(proj,10)
if __name__=='__main__':
 prepare()
 begin=time.perf_counter()
 d=Desk(1920);demo(d,0);d.save('relief-detail.png')
 print('native ms',round(1000.*(time.perf_counter()-begin),1),flush=True)
 from stills import sheet
 sheet(demo,[0,1,2,3],'relief-study',784,2,1.22)

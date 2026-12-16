// Nibsail flatbed renderer. Four interleaved BGRA8 channels, premultiplied.
// All raster buffers are provided and checked on the Python side. No global mutable state.
#include <cstdint>
#include <cmath>
#include <algorithm>
#include <emmintrin.h>

#ifdef _WIN32
#define EX extern "C" __declspec(dllexport)
#define INLINE __forceinline
#else
#define EX extern "C" __attribute__((visibility("default")))
#define INLINE __attribute__((always_inline)) inline
#endif
using Pixel=uint32_t;
using Vec=__m128i;
using std::max;
using std::min;
static INLINE Vec zero(){return _mm_setzero_si128();}
static INLINE Vec u16(uint32_t color){return _mm_unpacklo_epi8(_mm_cvtsi32_si128(int(color)),zero());}
static INLINE Vec pair16(const Pixel* x){return _mm_unpacklo_epi8(_mm_loadl_epi64(reinterpret_cast<const Vec*>(x)),zero());}
static INLINE Vec scale16(Vec v,int weight){
    return _mm_srli_epi16(_mm_add_epi16(_mm_mullo_epi16(v,_mm_set1_epi16(short(weight))),
                                        _mm_set1_epi16(128)),8);
}
static INLINE Vec mix16(Vec a, Vec b, int weight){
    Vec dd=_mm_add_epi16(_mm_slli_epi16(a,8),_mm_mullo_epi16(_mm_sub_epi16(b,a),_mm_set1_epi16(short(weight))));
    return _mm_srli_epi16(_mm_add_epi16(dd,_mm_set1_epi16(128)),8);
}
static INLINE Vec fetch(const Pixel* src,int w,float x,float y){
    int i=int(x),j=int(y);
    auto p=src+(j*w+i);
    int dx=int((x-float(i))*256.f),dy=int((y-float(j))*256.f);
    Vec a=pair16(p),b=pair16(p+w),c=mix16(a,b,dy);
    return mix16(c,_mm_srli_si128(c,8),dx);
}
static INLINE Pixel pack(Vec out){return Pixel(_mm_cvtsi128_si32(_mm_packus_epi16(out,out)));}
static INLINE void over(Pixel* dst,Vec color){
    int alpha=_mm_extract_epi16(color,3);
    if(alpha<=0) return;
    if(alpha<255) color=_mm_add_epi16(color,scale16(u16(*dst),256-alpha-(alpha>>7)));
    *dst=pack(color);
}
static INLINE float sat(float x){return max(0.f,min(1.f,x));}
static INLINE float herm(float x){x=sat(x);return x*x*(3.f-2.f*x);}
static INLINE int sat256(float x){return max(0,min(256,int(256.f*x+.5f)));}
static INLINE bool inside(float x,float y,int sx,int sy){
    return x>=0.f && x<sx-1 && y>=0.f && y<sy-1;
}
static INLINE float interp(const float* in,int w,float x,float y){
    int u=int(x),v=int(y);float a=x-u,b=y-v;
    auto p=in+v*w+u;
    return (p[0]+(p[1]-p[0])*a)*(1-b)+(p[w]+(p[w+1]-p[w])*a)*b;
}
static INLINE Vec gain(Vec c,int g){
    auto scaled=_mm_srli_epi16(_mm_add_epi16(_mm_mullo_epi16(c,_mm_set_epi16(0,0,0,0,128,short(g),short(g),short(g))),_mm_set1_epi16(64)),7);
    // Keep lit premultiplied samples within alpha before mixing toward another color.
    return _mm_min_epi16(scaled,_mm_shufflelo_epi16(c,_MM_SHUFFLE(3,3,3,3)));
}

// Inverse transform is embedded as a 2 by 3 matrix in source sample coordinates.
// Both matrices describe locations at the ends of the shutter opening.
EX void ink_affine(Pixel *dst,int w,int h,const Pixel *src,int sw,int sh,
                   const float *arg,int x0,int y0,int x1,int y1,int opacity,int samples){
    if(w<1 || h<1 || sw<2 || sh<2 || opacity<1)return;
    opacity=min(256,opacity); samples=min(64,max(1,samples));
    x0=max(x0,0); x1=min(x1,w); y0=max(y0,0); y1=min(y1,h);
    const float* p=arg;const float* q=arg+6;
    int inv=int(32768.f/samples+.5f);
    for(int y=y0;y<y1;++y){
        Pixel *row=dst+y*w;
        float u=p[1]*y+p[2],v=p[4]*y+p[5];
        if(samples==1){
            if(p[3]==0.f && (v<0.f || v>=sh-1))continue;
            for(int x=x0;x<x1;++x){
                float i=u+p[0]*x,j=v+p[3]*x;
                if(!inside(i,j,sw,sh))continue;
                Vec a=fetch(src,sw,i,j);
                if(opacity!=256)a=scale16(a,opacity);
                over(row+x,a);
            }
        }else{
            float un=q[1]*y+q[2],vn=q[4]*y+q[5];
            const float norm=1.f/samples;
            for(int x=x0;x<x1;++x){
                float i=u+p[0]*x,j=v+p[3]*x;
                float di=(un+q[0]*x-i)*norm,dj=(vn+q[3]*x-j)*norm;
                i+=.5f*di;j+=.5f*dj;
                Vec sum=zero();
                for(int s=0;s<samples;++s){
                    if(inside(i,j,sw,sh))sum=_mm_add_epi16(sum,fetch(src,sw,i,j));
                    i+=di;j+=dj;
                }
                Vec avg=_mm_mulhi_epu16(_mm_add_epi16(_mm_slli_epi16(sum,1),_mm_set1_epi16(short(samples))),_mm_set1_epi16(short(inv)));
                if(opacity!=256)avg=scale16(avg,opacity);
                over(row+x,avg);
            }
        }
    }
}

// Projected cloth. Positions use real output pixel coordinates. (u,v) refer to the painted texture,
// not a normalized screen rectangle. The last component is a local illumination multiplier.
struct Vertex{float x,y,u,v,light;};
static INLINE float lerp(float a,float b,float t){return a+(b-a)*t;}
static INLINE Vertex on(const Vertex& a,const Vertex& b,float y){
    float t=(y-a.y)/(b.y-a.y);
    return {lerp(a.x,b.x,t),y,lerp(a.u,b.u,t),lerp(a.v,b.v,t),lerp(a.light,b.light,t)};
}
static INLINE int ceilhalf(float x){return int(std::ceil(x-.5f));}
static void triangle(Pixel *dst,int w,int h,const Pixel *src,int sw,int sh,Vertex a,Vertex b,Vertex c,int opacity){
    if(b.y<a.y)std::swap(a,b);
    if(c.y<a.y)std::swap(a,c);
    if(c.y<b.y)std::swap(b,c);
    if(c.y<=.5f || a.y>=h-.5f || c.y-a.y<1.e-6f)return;
    if(max(a.x,max(b.x,c.x))<=.5f || min(a.x,min(b.x,c.x))>=w-.5f)return;
    int top=max(0,ceilhalf(a.y)),bottom=min(h,ceilhalf(c.y));
    for(int y=top;y<bottom;++y){
        float sy=y+.5f;
        Vertex left=on(a,c,sy),right=sy<b.y?on(a,b,sy):on(b,c,sy);
        if(left.x>right.x)std::swap(left,right);
        int x0=max(0,ceilhalf(left.x)), x1=min(w,ceilhalf(right.x));
        if(x1<=x0 || right.x-left.x<1.e-6f)continue;
        float scale=1.f/(right.x-left.x);
        float du=(right.u-left.u)*scale,dv=(right.v-left.v)*scale,dg=(right.light-left.light)*scale;
        float xoff=(x0+.5f)-left.x;
        float u=left.u+xoff*du,v=left.v+xoff*dv,g=left.light+xoff*dg;
        auto out=dst+y*w;
        for(int x=x0;x<x1;++x){
            if(inside(u,v,sw,sh)){
                Vec z=fetch(src,sw,u,v);
                if(opacity!=256)z=scale16(z,opacity);
                int l=max(0,min(252,int(128.f*g+.5f)));
                if(l!=128)z=gain(z,l);
                over(out+x,z);
            }
            u+=du;v+=dv;g+=dg;
        }
    }
}
EX void ink_mesh(Pixel *dst,int w,int h,const Pixel *src,int sw,int sh,const Vertex *vert,int rows,int cols,int opacity){
    if(opacity<1)return;
    for(int y=0;y<rows-1;++y){
        for(int x=0;x<cols-1;++x){
            auto a=vert+y*cols+x;auto b=a+1;auto c=a+cols;auto d=c+1;
            triangle(dst,w,h,src,sw,sh,*a,*b,*c,opacity);
            triangle(dst,w,h,src,sw,sh,*c,*b,*d,opacity);
        }
    }
}

// Arrival field compositor. order[] is in frame numbers. Foreground may be a solid ink or texture.
// The narrow wet edge belongs to newly exposed pigment. Color blends in premultiplied space.
EX void ink_reveal(Pixel *dst,int w,int h,const Pixel *ink,int sw,int sh,
                   const float *order,int ow,int oh,int left,int top,const float *m,
                   float moment,float softness,float band,float density,
                   Pixel solid,int opacity,int invert){
    int i0=max(0,-left),j0=max(0,-top),i1=min(ow,w-left),j1=min(oh,h-top);
    float ksoft=1.f/max(.0001f,softness),kb=1.f/max(.0001f,band);
    for(int j=j0; j<j1; ++j){
        auto out=dst+(top+j)*w+left;
        auto ord=order+j*ow;
        float u0=m[1]*j+m[2],v0=m[4]*j+m[5];
        for(int i=i0; i<i1;++i){
            float lev=moment-ord[i];
            if(invert)lev=-lev;
            if(lev<=-.5f*softness)continue;
            int a=lev>=.5f*softness?opacity:int(opacity*herm(.5f+lev*ksoft)+.5f);
            if(a<=0)continue;
            Vec z;
            if(ink){
                float u=u0+m[0]*i,v=v0+m[3]*i;
                if(!inside(u,v,sw,sh))continue;
                z=fetch(ink,sw,u,v);
            }else z=u16(solid);
            if(a!=256)z=scale16(z,a);
            if(lev<band && density>0.f){
                float d=1.f-herm(max(0.f,lev)*kb);
                z=gain(z,int(128.f*(1.f-density*d)+.5f));
            }
            over(out+i,z);
        }
    }
}

// Elliptical bristle impressions. The field stores the first contact time for each pixel.
// A strand is stationary across a stroke. High frequency tooth belongs to the canvas.
struct Impression {float x,y,tx,ty,rx,ry,moment,span,fuzz;};
static INLINE uint32_t hash32(uint32_t x){
    x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16;
    return x;
}
static INLINE float grit(uint32_t seed){return float(hash32(seed)>>8)*(1.f/16777216.f);}
static INLINE float strand(float v,uint32_t seed){
    int k=int(std::floor(v)); float t=v-k;
    return lerp(grit(uint32_t(k)+seed),grit(uint32_t(k+1)+seed),t);
}
EX void ink_stamp(float *dst,int w,int h,const Impression *path,int n,uint32_t seed){
    for(int q=0;q<n;q++){
        auto v=path[q];
        float radius=max(v.rx,v.ry)*1.12f+2.f;
        int x0=max(0,int(v.x-radius)),x1=min(w,int(v.x+radius+2));
        int y0=max(0,int(v.y-radius)),y1=min(h,int(v.y+radius+2));
        float sx=1.f/max(v.rx,.01f),sy=1.f/max(v.ry,.01f);
        for(int y=y0;y<y1;y++){
            float dy=(y+.5f)-v.y;
            auto p=dst+y*w;
            for(int x=x0;x<x1;x++){
                if(p[x]<v.moment-v.span)continue;
                float dx=(x+.5f)-v.x;
                float a=(v.tx*dx+v.ty*dy)*sx;
                float b=(-v.ty*dx+v.tx*dy)*sy;
                float r=a*a+b*b;
                if(r>1.22f)continue;
                float fiber=0.f;
                if(v.fuzz>0.f){
                    fiber=.50f*strand(b*28.f,seed)+.25f*strand(b*91.f,seed+3181u)+.25f*strand(b*193.f,seed+1063u);
                    float sand=grit(unsigned(w)*y+x+seed);
                    float gap=(fiber-.45f)*.65f+(sand-.45f)*.24f;
                    if(r>1.f+gap*v.fuzz) continue;
                }else if(r>1.f)continue;
                float k=v.moment+v.span*(.31f*r-.42f*a+(fiber-.5f)*v.fuzz);
                if(k<p[x])p[x]=k;
            }
        }
    }
}

// A paint-order mask accumulating in one region. Grain is generated once and remains fixed to the stroke.
EX void ink_trace(Pixel* dst,int w,int h,const Pixel *src,const float* mask,float frame,float feather,
                  int x0,int y0,int x1,int y1,int opacity){
    x0=max(0,x0);x1=min(w,x1);y0=max(0,y0);y1=min(h,y1);
    float scale=1.f/max(feather,.0001f);
    for(int y=y0;y<y1;y++){
        auto p=dst+y*w;auto q=src+y*w;auto ord=mask+y*w;
        for(int x=x0;x<x1;x++){
            float t=(frame-ord[x])*scale+.5f;
            if(t<=0 || q[x]==0)continue;
            Vec c=u16(q[x]);int a=t>=1.f?opacity:int(herm(t)*opacity+.5f);
            if(a!=256)c=scale16(c,a);
            over(p+x,c);
        }
    }
}


// The seabird is an articulated, textured form. Closer geometry hides farther geometry inside
// a scratch buffer. Each call processes one complete material net and leaves its z values behind.
struct BirdVertex {float x,y,u,v,light,z;};
static INLINE BirdVertex cutrow(const BirdVertex& a,const BirdVertex& b,float y){
    float t=(y-a.y)/(b.y-a.y);
    return {lerp(a.x,b.x,t),y,lerp(a.u,b.u,t),lerp(a.v,b.v,t),
            lerp(a.light,b.light,t),lerp(a.z,b.z,t)};
}
static void facet(Pixel *dst,float *depth,int w,int h,const Pixel *src,int sw,int sh,
                  BirdVertex a,BirdVertex b,BirdVertex c,int flat,Pixel ivory){
    if(b.y<a.y)std::swap(a,b);
    if(c.y<a.y)std::swap(a,c);
    if(c.y<b.y)std::swap(b,c);
    if(c.y<=.5f||a.y>=h-.5f||c.y-a.y<1.e-6f)return;
    if(max(a.x,max(b.x,c.x))<=.5f||min(a.x,min(b.x,c.x))>=w-.5f)return;
    int top=max(0,ceilhalf(a.y)),bottom=min(h,ceilhalf(c.y));
    for(int y=top;y<bottom;++y){
        float sy=y+.5f;
        BirdVertex left=cutrow(a,c,sy),right=sy<b.y?cutrow(a,b,sy):cutrow(b,c,sy);
        if(left.x>right.x)std::swap(left,right);
        int x0=max(0,ceilhalf(left.x)), x1=min(w,ceilhalf(right.x));
        if(x1<=x0 || right.x-left.x<1.e-6f)continue;
        float scale=1.f/(right.x-left.x);
        float du=(right.u-left.u)*scale,dv=(right.v-left.v)*scale,dg=(right.light-left.light)*scale,dz=(right.z-left.z)*scale;
        float offset=x0+.5f-left.x;
        float u=left.u+offset*du,v=left.v+offset*dv,g=left.light+offset*dg,z=left.z+offset*dz;
        auto out=dst+y*w;
        auto buf=depth+y*w;
        for(int x=x0;x<x1;++x){
            if(z>buf[x] && inside(u,v,sw,sh)){
                Vec ink=fetch(src,sw,u,v);
                int alpha=_mm_extract_epi16(ink,3);
                if(alpha>0){
                    if(g<.997f||g>1.003f)ink=gain(ink,min(246,max(0,int(g*128.f+.5f))));
                    if(flat){
                        Vec bleached=u16(ivory);
                        if(alpha<255)bleached=scale16(bleached,alpha+(alpha>>7));
                        ink=mix16(ink,bleached,flat);
                    }
                    if(alpha>248||out[x]==0)out[x]=pack(ink);
                    else over(out+x,ink);
                    if(alpha>88)buf[x]=z;
                }
            }
            u+=du;v+=dv;g+=dg;z+=dz;
        }
    }
}
EX void ink_bird(Pixel *dst,float *depth,int w,int h,const Pixel *src,int sw,int sh,
                 const BirdVertex *verts,int rows,int cols,int flat,Pixel ivory){
    for(int y=0;y<rows-1;++y){
        for(int x=0;x<cols-1;++x){
            auto a=verts+y*cols+x;auto b=a+1;auto c=a+cols;auto d=c+1;
            facet(dst,depth,w,h,src,sw,sh,*a,*b,*c,flat,ivory);
            facet(dst,depth,w,h,src,sw,sh,*c,*b,*d,flat,ivory);
        }
    }
}


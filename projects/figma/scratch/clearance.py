"""Closest separation of moving punctuation from the outgoing printed forms."""
from signoff import *
def shape_gap():
    ls=-.041;zA=210.
    wA=width('Two frames',zA,'Display',ls)
    zB=(wA-1.6)/width('One rally',1.,'Display',ls)
    xx=(1920.-wA-53.)*.5
    target=xx+wA+21.
    cx=960.-.360375*645.*.911;cy=498.
    w=1920;h=1080
    fields=[]
    for j in range(2):
        a=np.zeros((h,w,4),np.uint8)
        info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
        s=sk.Surface.MakeRasterDirect(info,a,w*4)
        c=s.getCanvas();c.clear(color(W))
        if not j:txt(c,'Two frames',xx,449.,zA,0,'Display',ls,0,base=0.)
        else:txt(c,'One rally',xx-6.,726.,zB,0,'Display',ls,0,base=0.)
        fields.append(cv.distanceTransform((a[:,:,0]>148).astype(np.uint8),cv.DIST_L2,5))
    for plan in [2,3,4]:
        points=[]
        for i in range(314):
            b=85.95+(86.91-85.95)*i/313
            leave=ramp(b,85.94,86.67)
            if leave>.98:break
            q=[]
            for j,(x,y,r) in enumerate(periods(i/313,target,cx,cy,plan)):
                v=y+(6 if j==0 else -7)*leave
                q.append(fields[j][round(v),round(x)]-r)
            points.append((b,*q))
        print(plan,tuple(map(float,min(points,key=lambda p:p[1]))),tuple(map(float,min(points,key=lambda p:p[2]))))
    print('period center',target,'mark center',cx)
if __name__=='__main__':shape_gap();prove()

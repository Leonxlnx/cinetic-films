from listens3 import *
import inspect
def measure(cm):
    src=inspect.getsource(environment_for)
    src=src.replace('0xf1fbff if','0 if').replace('def environment_for','def no_text')
    ns={}
    exec(src,globals(),ns)
    no_text=ns['no_text']
    result={}
    test=[X[0],X[1],(X[1][0],(1.46,.133,.73,.886))]
    for j,(choice,look) in enumerate(test):
        key='test-'+str(j)
        rows={}
        patch(cm,*look)
        for f in [2044,2049,2056,2067,2075,2086,2094,2101,2106]:
            room()
            def luma(paint):
                touch.environment=lambda scene: paint(scene,choice)
                im=cm.picture(f)
                im=im.resize((390,219),Image.Resampling.LANCZOS)
                rgb=np.asarray(im,dtype='f4')/255.
                rgb=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
                y=rgb@np.array([.2126,.7152,.0722],'f4')
                return y
            ink=luma(environment_for);base=luma(no_text)
            delta=np.maximum(ink-base,.0)
            yy,xx=np.indices(delta.shape)
            mask=(yy>72)&(yy<154)&(xx>56)&(xx<302)
            a=delta*mask
            keep=mask&(a>max(.1,a.max()*.64))
            if not keep.any():continue
            ratio=(ink+.05)/(base+.05)
            xs=xx[keep]
            ys=yy[keep]
            frac=(xs-xs.min())/max(1,xs.max()-xs.min())
            labs=ratio[keep]
            split=np.array([np.median(labs[abs(frac-(i+.5)/6)<1./12]) for i in range(6)])
            rows[f]=dict(frame=f,box=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],n=int(keep.sum()),center=[float(xs.mean()),float(ys.mean())],worst=float(np.nanmin(split)),center_ratio=float(np.median(labs)),p10=float(np.quantile(labs,.1)))
        print(j,'-'.join(str(round(r['center_ratio'],2)) for r in rows.values()),'worst','-'.join(str(round(r['worst'],2))for r in rows.values()))
        result[key]=dict(choice=choice,look=look,frames=rows)
    save(SEE/'listener-contrast.json',result)
if __name__=='__main__':
    cm=Camera(FORMATS['preview'])
    measure(cm)
    cm.finish()

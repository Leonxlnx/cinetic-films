"""Screen-space area sampling of our stationary print and diffuse layers.

The artist's surfaces are fixed in the coordinate system of the magazine
or screen. The camera moves through those coordinates continuously. This
rasterizes a fresh viewport at the subpixel position of each exposure.
"""
import numpy as np
import cv2
import skia as sk
import math
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)

class Stock:
    def __init__(self,img,xsize,ysize,depth=0):
        self.xsize=xsize
        self.ysize=ysize
        arr=np.asarray(img.toarray(colorType=sk.kBGRA_8888_ColorType,alphaType=sk.kPremul_AlphaType))
        self.base=arr.copy()
        self.levels=[self.base]
        for j in range(depth):
            data=self.levels[-1]
            h,w=data.shape[:2]
            self.levels.append(cv2.resize(data,((w+1)//2,(h+1)//2),interpolation=cv2.INTER_AREA))
    def paint(self,c,x=0.,y=0.,*,opacity=1.,edges=True):
        m=c.getTotalMatrix()
        zx=m.getScaleX()
        zy=m.getScaleY()
        if zx<=0. or zy<=0. or abs(m.getSkewX())+abs(m.getSkewY())>1e-6:return False
        x0=m.getTranslateX()+zx*x
        y0=m.getTranslateY()+zy*y
        width=self.xsize*zx
        height=self.ysize*zy
        x1=x0+width
        y1=y0+height
        clip=c.getDeviceClipBounds()
        left=max(clip.left(),math.floor(x0))
        right=min(clip.right(),math.ceil(x1))
        top=max(clip.top(),math.floor(y0))
        bottom=min(clip.bottom(),math.ceil(y1))
        W=right-left
        H=bottom-top
        if W<=0 or H<=0:return True
        def read(i):
            data=self.levels[i]
            ky=data.shape[0]/height
            kx=data.shape[1]/width
            xoff=(left+.5-x0)*kx-.5
            yoff=(top+.5-y0)*ky-.5
            matrix=np.asarray([[kx,0.,xoff],[0.,ky,yoff]],np.float64)
            return cv2.warpAffine(data,matrix,(W,H),
                    flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,
                    borderMode=cv2.BORDER_REPLICATE)
        lod=max(0.,min(len(self.levels)-1,math.log2(self.base.shape[1]/width)-.63))
        i=int(lod)
        u=lod-i
        arr=read(i)
        if u>.008:
            arr=cv2.addWeighted(arr,1.-u,read(i+1),u,0.)
        # Linear fractional coverage on all four paper edges, in premultiplied BGRA.
        if edges:
            if left<x0:arr[:,0]=np.rint(arr[:,0]*(1.+left-x0)).astype('u1')
            if right>x1:arr[:,-1]=np.rint(arr[:,-1]*(1.+x1-right)).astype('u1')
            if top<y0:arr[0,:]=np.rint(arr[0,:]*(1.+top-y0)).astype('u1')
            if bottom>y1:arr[-1,:]=np.rint(arr[-1,:]*(1.+y1-bottom)).astype('u1')
        img=sk.Image.fromarray(arr,colorType=sk.kBGRA_8888_ColorType,
                               alphaType=sk.kPremul_AlphaType,copy=False)
        c.save()
        c.resetMatrix()
        if opacity>=.999:c.drawImage(img,float(left),float(top))
        else:
            c.drawImage(img,float(left),float(top),sk.SamplingOptions(),sk.Paint(Alphaf=opacity))
        c.restore()
        return True

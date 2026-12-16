"""The same premultiplied drawing surface without allocating a 3D stage.
Use this only for ranges composed entirely of editor and type shots.
"""
from paths import ROOT,guard,np
import skia as sk

class Paper:
    def __init__(self,width):
        self.w=w=width
        self.h=h=w*9//16
        self.ui_data=np.zeros((h,w,4),'u1')
        info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(info,self.ui_data,w*4)
        self.c=self.surface.getCanvas()
        self.c.scale(w/1920,w/1920)
    def start(self):
        guard.budget(ROOT)
        self.c.clear(0)

